from collections.abc import Iterator
from dataclasses import dataclass
from itertools import count

from lark import Token, Tree

from shell_lang.flatten import Item, flatten
from shell_lang.forms import (
    Arm,
    Assign,
    Case,
    Clause,
    Command,
    CommandRef,
    Dup,
    EnvRef,
    For,
    Function,
    FunctionRef,
    Group,
    Grouping,
    If,
    Literal,
    Param,
    Pipeline,
    Redirect,
    Script,
    Simple,
    Statement,
    Test,
    Until,
    Variable,
    VariableRef,
    While,
    Word,
)
from shell_lang.heredoc import HereBody, Stripped, original_position, scan
from shell_lang.parser import ParseError, parse
from shell_lang.scopes import Binding, Scope, ScopeSet, resolve
from shell_lang.words import Context, build, here, is_environment, is_special

CORE_KEYWORDS: list[str] = [
    "if",
    "then",
    "elif",
    "else",
    "fi",
    "for",
    "in",
    "do",
    "done",
    "while",
    "until",
    "case",
    "esac",
    "function",
    "{",
    "}",
    "!",
]


class UnboundVariableError(Exception):
    pass


@dataclass
class Cursor:
    items: list[Item]
    index: int


@dataclass
class Walker:
    stripped: Stripped
    functions: list[Binding]
    variables: list[Binding]
    core: list[Binding]
    commands: list[tuple[Simple, str, ScopeSet]]
    context: Context


def peek(cursor: Cursor) -> Item | None:
    if cursor.index < len(cursor.items):
        return cursor.items[cursor.index]
    return None


def advance(cursor: Cursor) -> Item:
    item: Item = cursor.items[cursor.index]
    cursor.index = cursor.index + 1
    return item


def position_of(item: Item | None, walker: Walker) -> int:
    if item is None or item.node is None:
        return 0
    node: Tree[Token] | Token = item.node
    start: int | None = node.start_pos if isinstance(node, Token) else node.meta.start_pos
    return original_position(walker.stripped, start if start is not None else 0)


def fail(item: Item | None, walker: Walker, message: str) -> ParseError:
    return ParseError(message, position_of(item, walker))


def plain_text(node: Tree[Token] | Token) -> str | None:
    if isinstance(node, Token):
        return str(node) if node.type in ("BARE", "CMD_BARE") else None
    if node.data not in ("word", "command_word", "piece"):
        return None
    parts: list[str] = []
    for child in node.children:
        text: str | None = plain_text(child)
        if text is None:
            return None
        parts.append(text)
    return "".join(parts)


def keyword_at(item: Item | None, walker: Walker, scopes: ScopeSet) -> str | None:
    if item is None or item.kind != "word" or item.node is None:
        return None
    text: str | None = plain_text(item.node)
    if text is None:
        return None
    found: Binding | None = resolve(text, scopes, walker.core + walker.functions)
    if found is None or not any(found is core for core in walker.core):
        return None
    return text


def skip_separators(cursor: Cursor) -> None:
    item: Item | None = peek(cursor)
    while item is not None and item.kind == "sep":
        advance(cursor)
        item = peek(cursor)


def expect_keyword(cursor: Cursor, walker: Walker, scopes: ScopeSet, word: str) -> None:
    item: Item | None = peek(cursor)
    if keyword_at(item, walker, scopes) != word:
        raise fail(item, walker, f"expected {word}")
    advance(cursor)


def expect_close(cursor: Cursor, walker: Walker) -> None:
    item: Item | None = peek(cursor)
    if item is None or item.kind != "close":
        raise fail(item, walker, "expected )")
    advance(cursor)


def parse_statements(
    cursor: Cursor,
    walker: Walker,
    scopes: ScopeSet,
    stops: set[str],
    arm: bool,
) -> list[Statement]:
    statements: list[Statement] = []
    while True:
        skip_separators(cursor)
        item: Item | None = peek(cursor)
        if item is None or item.kind == "close":
            break
        if item.kind == "dsemi":
            if not arm:
                raise fail(item, walker, "unexpected ;;")
            advance(cursor)
            break
        if keyword_at(item, walker, scopes) in stops:
            break
        statements.append(parse_statement(cursor, walker, scopes))
    return statements


def parse_statement(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Statement:
    pipelines: list[Pipeline] = [parse_pipeline(cursor, walker, scopes)]
    operators: list[str] = []
    background: bool = False
    while True:
        item: Item | None = peek(cursor)
        if item is not None and item.kind == "andor":
            advance(cursor)
            operators.append(item.text)
            pipelines.append(parse_pipeline(cursor, walker, scopes))
        elif item is not None and item.kind == "bg":
            advance(cursor)
            background = True
            break
        else:
            break
    return Statement(pipelines, operators, background)


def parse_pipeline(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Pipeline:
    negate: bool = keyword_at(peek(cursor), walker, scopes) == "!"
    if negate:
        advance(cursor)
    commands: list[Command] = [parse_command(cursor, walker, scopes)]
    item: Item | None = peek(cursor)
    while item is not None and item.kind == "pipe":
        advance(cursor)
        commands.append(parse_command(cursor, walker, scopes))
        item = peek(cursor)
    return Pipeline(commands, negate)


def parse_command(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Command:
    item: Item | None = peek(cursor)
    if item is None:
        raise fail(item, walker, "expected a command")
    if item.kind == "open":
        advance(cursor)
        body: list[Statement] = parse_statements(cursor, walker, scopes, set(), False)
        expect_close(cursor, walker)
        return Grouping(Script(body))
    if item.kind == "test_open":
        return parse_test(cursor, walker, scopes)
    if item.kind == "fname":
        return parse_function(cursor, walker, scopes)
    keyword: str | None = keyword_at(item, walker, scopes)
    if keyword is None:
        return parse_simple(cursor, walker, scopes)
    advance(cursor)
    if keyword == "if":
        return parse_if(cursor, walker, scopes)
    if keyword in ("while", "until"):
        return parse_loop(keyword, cursor, walker, scopes)
    if keyword == "for":
        return parse_for(cursor, walker, scopes)
    if keyword == "case":
        return parse_case(cursor, walker, scopes)
    if keyword == "{":
        body_group: list[Statement] = parse_statements(cursor, walker, scopes, {"}"}, False)
        expect_keyword(cursor, walker, scopes, "}")
        return Group(Script(body_group))
    if keyword == "function":
        return parse_function_keyword(cursor, walker, scopes)
    raise fail(item, walker, f"unexpected {keyword}")


def parse_if(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> If:
    clauses: list[Clause] = [parse_clause(cursor, walker, scopes)]
    otherwise: Script | None = None
    while keyword_at(peek(cursor), walker, scopes) == "elif":
        advance(cursor)
        clauses.append(parse_clause(cursor, walker, scopes))
    if keyword_at(peek(cursor), walker, scopes) == "else":
        advance(cursor)
        otherwise = Script(parse_statements(cursor, walker, scopes, {"fi"}, False))
    expect_keyword(cursor, walker, scopes, "fi")
    return If(clauses, otherwise)


def parse_clause(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Clause:
    condition: Script = Script(
        parse_statements(cursor, walker, scopes, {"then"}, False)
    )
    expect_keyword(cursor, walker, scopes, "then")
    body: Script = Script(
        parse_statements(cursor, walker, scopes, {"elif", "else", "fi"}, False)
    )
    return Clause(condition, body)


def parse_loop(keyword: str, cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Command:
    condition: Script = Script(parse_statements(cursor, walker, scopes, {"do"}, False))
    expect_keyword(cursor, walker, scopes, "do")
    body: Script = Script(parse_statements(cursor, walker, scopes, {"done"}, False))
    expect_keyword(cursor, walker, scopes, "done")
    if keyword == "while":
        return While(condition, body)
    return Until(condition, body)


def parse_for(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> For:
    name_item: Item | None = peek(cursor)
    if name_item is None or name_item.kind != "word" or name_item.node is None:
        raise fail(name_item, walker, "expected a loop variable")
    name: str | None = plain_text(name_item.node)
    if name is None:
        raise fail(name_item, walker, "expected a loop variable")
    advance(cursor)
    body_scopes: ScopeSet = scopes | frozenset({Scope(next(walker.context.fresh))})
    binding: Binding = Binding(name, body_scopes, node_of(name_item, walker))
    walker.variables.append(binding)
    words: list[Word] | None = None
    if keyword_at(peek(cursor), walker, scopes) == "in":
        advance(cursor)
        words = []
        item: Item | None = peek(cursor)
        while item is not None and item.kind == "word":
            words.append(build(node_of(item, walker), walker.context, scopes))
            advance(cursor)
            item = peek(cursor)
    skip_separators(cursor)
    expect_keyword(cursor, walker, scopes, "do")
    body: Script = Script(parse_statements(cursor, walker, body_scopes, {"done"}, False))
    expect_keyword(cursor, walker, scopes, "done")
    return For(VariableRef(binding, True), words, body)


def parse_case(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Case:
    subject_item: Item | None = peek(cursor)
    if subject_item is None or subject_item.kind != "word" or subject_item.node is None:
        raise fail(subject_item, walker, "expected a word after case")
    subject: Word = build(node_of(subject_item, walker), walker.context, scopes)
    advance(cursor)
    expect_keyword(cursor, walker, scopes, "in")
    arms: list[Arm] = []
    while True:
        skip_separators(cursor)
        item: Item | None = peek(cursor)
        if item is None:
            raise fail(item, walker, "expected esac")
        if keyword_at(item, walker, scopes) == "esac":
            advance(cursor)
            break
        arms.append(parse_arm(cursor, walker, scopes))
    return Case(subject, arms)


def parse_arm(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Arm:
    patterns: list[Word] = []
    while True:
        item: Item | None = peek(cursor)
        if item is None:
            raise fail(item, walker, "expected )")
        if item.kind == "word" and item.node is not None:
            patterns.append(build(item.node, walker.context, scopes))
        elif item.kind != "pipe":
            if item.kind == "caseclose":
                advance(cursor)
                break
            raise fail(item, walker, "expected a case pattern")
        advance(cursor)
    body: Script = Script(parse_statements(cursor, walker, scopes, {"esac"}, True))
    return Arm(patterns, body)


def node_of(item: Item, walker: Walker) -> Tree[Token] | Token:
    if item.node is None:
        raise fail(item, walker, "missing token")
    return item.node


def parse_test(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Test:
    advance(cursor)
    items: list[Word] = []
    while True:
        item: Item | None = peek(cursor)
        if item is None:
            raise fail(item, walker, "expected ]]")
        if item.kind == "test_close":
            advance(cursor)
            break
        if item.kind == "word":
            items.append(build(node_of(item, walker), walker.context, scopes))
        elif item.kind in ("andor", "pipe", "lpar", "rpar"):
            items.append(Literal(item.text))
        else:
            raise fail(item, walker, "unexpected token in [[ ]]")
        advance(cursor)
    return Test(items)


def function_body(
    cursor: Cursor, walker: Walker, scopes: ScopeSet, name_item: Item, binding: Binding
) -> Function:
    body_scopes: ScopeSet = scopes | frozenset({Scope(next(walker.context.fresh))})
    command: Command = parse_command(cursor, walker, body_scopes)
    if not isinstance(command, Group):
        raise fail(name_item, walker, "expected a { } function body")
    return Function(binding, command.body)


def parse_function(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Function:
    name_item: Item = advance(cursor)
    node: Tree[Token] | Token = node_of(name_item, walker)
    if not isinstance(node, Tree):
        raise fail(name_item, walker, "expected a function name")
    name: str = "".join(str(child) for child in node.children)
    parens: Item | None = peek(cursor)
    if parens is None or parens.kind != "funcparens":
        raise fail(parens, walker, "expected ()")
    advance(cursor)
    binding: Binding = Binding(name, scopes, node)
    walker.functions.append(binding)
    return function_body(cursor, walker, scopes, name_item, binding)


def parse_function_keyword(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Function:
    name_item: Item | None = peek(cursor)
    if name_item is None or name_item.kind != "word":
        raise fail(name_item, walker, "expected a function name")
    name: str | None = plain_text(node_of(name_item, walker))
    if name is None:
        raise fail(name_item, walker, "expected a function name")
    advance(cursor)
    parens: Item | None = peek(cursor)
    if parens is not None and parens.kind == "funcparens":
        advance(cursor)
    binding: Binding = Binding(name, scopes, node_of(name_item, walker))
    walker.functions.append(binding)
    return function_body(cursor, walker, scopes, name_item, binding)


def assignment(item: Item, walker: Walker, scopes: ScopeSet) -> Assign:
    node: Tree[Token] | Token = node_of(item, walker)
    if not isinstance(node, Tree):
        raise fail(item, walker, "expected an assignment")
    name: str = str(node.children[0])[:-1]
    value: Word | None = None
    for child in node.children[1:]:
        if isinstance(child, Tree):
            value = build(child, walker.context, scopes)
    if is_environment(name):
        return Assign(EnvRef(name, True), value)
    found: Binding | None = resolve(name, scopes, walker.variables)
    binding: Binding = found if found is not None else Binding(name, scopes, node)
    if found is None:
        walker.variables.append(binding)
    return Assign(VariableRef(binding, True), value)


def redirection(item: Item, walker: Walker, scopes: ScopeSet) -> Redirect | Dup:
    node: Tree[Token] | Token = node_of(item, walker)
    if not isinstance(node, Tree):
        raise fail(item, walker, "expected a redirection")
    tokens: list[Token] = [child for child in node.children if isinstance(child, Token)]
    words: list[Tree[Token] | Token] = [child for child in node.children if isinstance(child, Tree)]
    numbers: list[Token] = [token for token in tokens if token.type == "IO_NUMBER"]
    operator: Token = next(token for token in tokens if token.type in ("REDIR", "DUP"))
    fd: int | None = int(str(numbers[0])) if numbers else None
    if operator.type == "DUP":
        target_fd: int = int(str(next(token for token in tokens if token.type == "FD")))
        default_dup: int = 0 if str(operator).startswith("<") else 1
        return Dup(fd if fd is not None else default_dup, str(operator), target_fd)
    op: str = str(operator)
    default_fd: int = 0 if op.startswith("<") else 1
    number: int = fd if fd is not None else default_fd
    if op in ("<<", "<<-"):
        document: HereBody = next(walker.context.heredocs)
        return Redirect(number, op, here(document, walker.context, scopes))
    return Redirect(number, op, build(words[0], walker.context, scopes))


def parse_simple(cursor: Cursor, walker: Walker, scopes: ScopeSet) -> Simple:
    assigns: list[Assign] = []
    args: list[Word] = []
    redirects: list[Redirect | Dup] = []
    head_seen: bool = False
    head_word: Word | None = None
    head_name: str | None = None
    item: Item | None = peek(cursor)
    while item is not None and item.kind in ("assign", "word", "redir"):
        advance(cursor)
        if item.kind == "assign":
            assigns.append(assignment(item, walker, scopes))
        elif item.kind == "redir":
            redirects.append(redirection(item, walker, scopes))
        elif head_seen:
            args.append(build(node_of(item, walker), walker.context, scopes))
        else:
            head_seen = True
            head_word = build(node_of(item, walker), walker.context, scopes)
            head_name = plain_text(node_of(item, walker))
        item = peek(cursor)
    if not head_seen and not assigns:
        raise fail(item, walker, "expected a command")
    if head_seen and head_name is not None:
        simple: Simple = Simple(None, args, redirects, assigns)
        walker.commands.append((simple, head_name, scopes))
        return simple
    if head_word is not None:
        return Simple(None, [head_word] + args, redirects, assigns)
    return Simple(None, args, redirects, assigns)


def expand_block(tree: Tree[Token], walker: Walker, scopes: ScopeSet) -> Script:
    cursor: Cursor = Cursor(flatten(tree), 0)
    statements: list[Statement] = parse_statements(cursor, walker, scopes, set(), False)
    leftover: Item | None = peek(cursor)
    if leftover is not None:
        raise fail(leftover, walker, "unexpected token")
    return Script(statements)


def expand(source: str) -> Script:
    stripped: Stripped = scan(source)
    tree: Tree[Token] = parse(source)
    core_scope: Scope = Scope(0)
    root: ScopeSet = frozenset({core_scope, Scope(1)})
    core: list[Binding] = [
        Binding(name, frozenset({core_scope}), Token("CORE", name))
        for name in CORE_KEYWORDS
    ]
    reads: list[tuple[Variable | Param, str, ScopeSet]] = []
    context: Context = Context(
        count(2),
        reads,
        iter(stripped.bodies),
        lambda block, ctx, scopes: expand_block(block, walker, scopes),
    )
    walker: Walker = Walker(stripped, [], [], core, [], context)
    cursor: Cursor = Cursor(flatten(tree), 0)
    statements: list[Statement] = parse_statements(cursor, walker, root, set(), False)
    leftover: Item | None = peek(cursor)
    if leftover is not None:
        raise fail(leftover, walker, "unexpected token")
    namespace: list[Binding] = walker.functions + walker.variables
    for variable, name, scopes in reads:
        found: Binding | None = resolve(name, scopes, namespace)
        if found is None:
            raise UnboundVariableError(name)
        variable.ref = VariableRef(found, False)
    for simple, name, scopes in walker.commands:
        callee: Binding | None = resolve(name, scopes, walker.functions)
        simple.command = FunctionRef(callee) if callee is not None else CommandRef(name)
    return Script(statements)
