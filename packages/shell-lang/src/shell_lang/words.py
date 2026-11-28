import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from lark import Token, Tree

from shell_lang.forms import (
    Arith,
    Concat,
    DoubleQuoted,
    EnvRef,
    Here,
    Literal,
    Param,
    Script,
    SingleQuoted,
    Special,
    Subst,
    Variable,
    Word,
)
from shell_lang.heredoc import HereBody
from shell_lang.scopes import ScopeSet

SPECIAL_CHARACTERS: str = "?#@*$!-"
NAME_PATTERN: re.Pattern[str] = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
EXPANSION_PATTERN: re.Pattern[str] = re.compile(
    r"\$([A-Za-z_][A-Za-z0-9_]*|[0-9]|[?#@*$!-])"
)


@dataclass
class Context:
    fresh: Iterator[int]
    reads: list[tuple[Variable | Param, str, ScopeSet]]
    heredocs: Iterator[HereBody]
    block: Callable[[Tree[Token], "Context", ScopeSet], Script]


def is_special(name: str) -> bool:
    return name.isdigit() or name in SPECIAL_CHARACTERS


def is_environment(name: str) -> bool:
    return name == name.upper()


def variable_word(name: str, ctx: Context, scopes: ScopeSet) -> Special | Variable:
    if is_special(name):
        return Special(name)
    if is_environment(name):
        return Variable(EnvRef(name, False))
    variable: Variable = Variable(None)
    ctx.reads.append((variable, name, scopes))
    return variable


def name_text(node: Tree[Token] | Token) -> str:
    if isinstance(node, Token):
        return str(node)
    return "".join(str(child) for child in node.children)


def build(node: Tree[Token] | Token, ctx: Context, scopes: ScopeSet) -> Word:
    if isinstance(node, Token):
        if node.type == "ESCAPED":
            return Literal(str(node)[1:])
        return Literal(str(node))
    match node.data:
        case "word" | "command_word" | "param_word" | "piece" | "dq_piece":
            parts: list[Word] = [build(child, ctx, scopes) for child in node.children]
            if not parts:
                return Literal("")
            if len(parts) == 1:
                return parts[0]
            return Concat(parts)
        case "single_quoted":
            return SingleQuoted(name_text(node))
        case "double_quoted":
            return DoubleQuoted([build(child, ctx, scopes) for child in node.children])
        case "variable_expansion":
            return variable_word(name_text(node.children[0]), ctx, scopes)
        case "param_expansion":
            return param(node, ctx, scopes)
        case "command_substitution":
            last: Tree[Token] | Token = node.children[-1]
            if not isinstance(last, Tree):
                raise ValueError("command substitution without a block")
            return Subst(ctx.block(last, ctx, scopes))
        case "arith_expansion":
            text: str = str(node.children[0])
            names: list[str] = [str(name) for name in NAME_PATTERN.findall(text)]
            variables: list[Variable] = []
            for name in names:
                if not is_special(name):
                    item: Special | Variable = variable_word(name, ctx, scopes)
                    if isinstance(item, Variable):
                        variables.append(item)
            return Arith(text, variables)
        case _:
            raise ValueError(f"cannot build word from {node.data}")


def param(node: Tree[Token], ctx: Context, scopes: ScopeSet) -> Param:
    name: str = name_text(node.children[0])
    op: str = ""
    word: Word | None = None
    for child in node.children[1:]:
        if isinstance(child, Token):
            op = str(child)
        else:
            word = build(child, ctx, scopes)
    if is_special(name):
        return Param(name, op, word, None)
    if is_environment(name):
        return Param(name, op, word, EnvRef(name, False))
    pending: Param = Param(name, op, word, None)
    ctx.reads.append((pending, name, scopes))
    return pending


def here(document: HereBody, ctx: Context, scopes: ScopeSet) -> Here:
    if document.quoted:
        return Here(document.delimiter, document.body, False, [Literal(document.body)])
    parts: list[Word] = []
    cursor: int = 0
    for match in EXPANSION_PATTERN.finditer(document.body):
        if match.start() > cursor:
            parts.append(Literal(document.body[cursor : match.start()]))
        parts.append(variable_word(match.group(1), ctx, scopes))
        cursor = match.end()
    if cursor < len(document.body):
        parts.append(Literal(document.body[cursor:]))
    return Here(document.delimiter, document.body, True, parts)
