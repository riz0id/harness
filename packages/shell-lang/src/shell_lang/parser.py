import bashlex
import bashlex.ast
import bashlex.errors

from shell_lang.ast import (
    AndOr,
    AndOrOp,
    Assignment,
    Duplicate,
    For,
    If,
    Pipeline,
    Program,
    Redirect,
    RedirectOp,
    SimpleCommand,
    Stage,
    While,
    Word,
)
from shell_lang.errors import InvalidSyntax, Unsupported
from shell_lang.word import is_name, parse_word

__all__: list[str] = ["parse"]

REDIRECT_OPS: dict[str, RedirectOp] = {op.value: op for op in RedirectOp}
AND_OR_OPS: dict[str, AndOrOp] = {op.value: op for op in AndOrOp}
SEPARATORS: frozenset[str] = frozenset({";", "\n"})
DUPLICATE_OUTPUT: str = ">&"
STANDARD_OUTPUT: int = 1
DESCRIPTORS: frozenset[int] = frozenset({0, 1, 2})
NO_EXPANSION: int = -1
ELSE: str = "else"
UNTIL: str = "until"
IN: str = "in"


def unsupported(source: str, node: bashlex.ast.node, construct: str) -> Unsupported:
    return Unsupported(source=source, position=node.pos[0], construct=construct)


def convert_redirect(source: str, node: bashlex.ast.node) -> Redirect | Duplicate:
    descriptor: int | str | None = node.input
    output: bashlex.ast.node | int | str = node.output

    if node.heredoc is not None:
        raise unsupported(source, node, "here-document")

    if isinstance(descriptor, str):
        raise unsupported(source, node, f"redirection of {descriptor}")

    if descriptor is not None and descriptor not in DESCRIPTORS:
        raise unsupported(source, node, f"redirection of descriptor {descriptor}")

    if node.type == DUPLICATE_OUTPUT and isinstance(output, int):
        if output not in DESCRIPTORS:
            raise unsupported(source, node, f"duplication of descriptor {output}")

        return Duplicate(
            descriptor=STANDARD_OUTPUT if descriptor is None else descriptor,
            target=output,
        )

    if node.type in REDIRECT_OPS and isinstance(output, bashlex.ast.node):
        return Redirect(
            descriptor=descriptor,
            op=REDIRECT_OPS[node.type],
            target=parse_word(source, output.pos[0], output.pos[1]),
        )

    raise unsupported(source, node, f"redirection {node.type}")


def convert_assignment(source: str, node: bashlex.ast.node) -> Assignment:
    start, end = node.pos
    name: str = source[start:end].split("=", 1)[0]
    value: int = start + len(name) + 1

    return Assignment(
        name=name,
        value=parse_word(source, value, end) if value < end else Word(parts=[]),
    )


def convert_command(source: str, node: bashlex.ast.node) -> SimpleCommand:
    assignments: list[Assignment] = []
    words: list[Word] = []
    redirects: list[Redirect | Duplicate] = []

    for part in node.parts:
        match part.kind:
            case "assignment":
                assignments.append(convert_assignment(source, part))
            case "word":
                words.append(parse_word(source, part.pos[0], part.pos[1]))
            case "redirect":
                redirects.append(convert_redirect(source, part))
            case kind:
                raise unsupported(source, part, kind)

    return SimpleCommand(assignments=assignments, words=words, redirects=redirects)


def sections(source: str, node: bashlex.ast.node) -> list[tuple[str, list[AndOr]]]:
    found: list[tuple[str, list[AndOr]]] = []
    keyword: str = ""

    for part in node.parts:
        if part.kind == "reservedword":
            keyword: str = part.word
        else:
            found.append((keyword, convert_list(source, part)))

    return found


def convert_if(source: str, node: bashlex.ast.node) -> If:
    found: list[tuple[str, list[AndOr]]] = sections(source, node)
    otherwise: list[AndOr] = found[-1][1] if found[-1][0] == ELSE else []
    branches: list[tuple[str, list[AndOr]]] = (
        found[:-1] if found[-1][0] == ELSE else found
    )
    result: If = If(condition=[], then=[], otherwise=otherwise)

    for (_, condition), (_, then) in reversed(
        [*zip(branches[0::2], branches[1::2], strict=True)]
    ):
        result: If = If(condition=condition, then=then, otherwise=otherwise)
        otherwise: list[AndOr] = [AndOr(first=Pipeline(commands=[result]), rest=[])]

    return result


def convert_while(source: str, node: bashlex.ast.node) -> While:
    (_, condition), (_, body) = sections(source, node)

    return While(condition=condition, body=body, until=node.kind == UNTIL)


def convert_for(source: str, node: bashlex.ast.node) -> For:
    name: bashlex.ast.node = node.parts[1]
    items: list[Word] = []
    body: list[AndOr] = []
    listed: bool = False

    if not is_name(source[name.pos[0] : name.pos[1]]):
        raise InvalidSyntax(source=source, position=name.pos[0])

    for part in node.parts[2:]:
        if part.kind == "reservedword":
            listed: bool = listed or part.word == IN
        elif part.kind == "word":
            items.append(parse_word(source, part.pos[0], part.pos[1]))
        else:
            body: list[AndOr] = convert_list(source, part)

    if not listed:
        raise unsupported(source, node, "for loop without in")

    return For(name=source[name.pos[0] : name.pos[1]], items=items, body=body)


def convert_compound(source: str, node: bashlex.ast.node) -> Stage:
    if len(node.redirects) > 0:
        raise unsupported(source, node, "redirection of a compound command")

    if len(node.list) != 1:
        raise unsupported(source, node, "group")

    inner: bashlex.ast.node = node.list[0]

    match inner.kind:
        case "if":
            return convert_if(source, inner)
        case "while" | "until":
            return convert_while(source, inner)
        case "for":
            return convert_for(source, inner)
        case kind:
            raise unsupported(source, inner, f"{kind} command")


def convert_pipeline(source: str, node: bashlex.ast.node) -> Pipeline:
    match node.kind:
        case "command":
            return Pipeline(commands=[convert_command(source, node)])
        case "compound":
            return Pipeline(commands=[convert_compound(source, node)])
        case "pipeline":
            commands: list[Stage] = []

            for part in node.parts:
                match part.kind:
                    case "command":
                        commands.append(convert_command(source, part))
                    case "pipe" if part.pipe == "|":
                        pass
                    case "pipe":
                        raise unsupported(source, part, part.pipe)
                    case "reservedword":
                        raise unsupported(source, part, "negation of a pipeline")
                    case "compound":
                        raise unsupported(
                            source, part, "compound command in a pipeline"
                        )
                    case kind:
                        raise unsupported(source, part, kind)

            return Pipeline(commands=commands)
        case kind:
            raise unsupported(source, node, f"{kind} command")


def and_or(pipelines: list[Pipeline], ops: list[AndOrOp]) -> AndOr:
    return AndOr(first=pipelines[0], rest=[*zip(ops, pipelines[1:], strict=True)])


def convert_list(source: str, node: bashlex.ast.node) -> list[AndOr]:
    items: list[AndOr] = []
    pipelines: list[Pipeline] = []
    ops: list[AndOrOp] = []

    for part in node.parts if node.kind == "list" else [node]:
        if part.kind != "operator":
            pipelines.append(convert_pipeline(source, part))
        elif part.op in AND_OR_OPS:
            ops.append(AND_OR_OPS[part.op])
        elif part.op in SEPARATORS:
            items.append(and_or(pipelines, ops))
            pipelines: list[Pipeline] = []
            ops: list[AndOrOp] = []
        else:
            raise unsupported(source, part, part.op)

    if len(pipelines) > 0:
        items.append(and_or(pipelines, ops))

    return items


def parse(source: str) -> Program:
    """
    Parse *source* as a program of the supported shell language.

    The language is simple commands joined by ``|`` into pipelines, pipelines
    joined by ``&&`` and ``||``, and those separated by ``;`` or a newline. A
    command may start with assignments, redirect a descriptor with ``<``,
    ``>`` and ``>>``, and duplicate an output descriptor as ``2>&1`` does.
    ``if``, ``while``, ``until`` and ``for … in`` may stand where a pipeline of
    one command does, without redirections. Words keep their quoting, as
    :func:`~shell_lang.word.parse_word` describes. A comment is ignored.

    :param source: The source to parse.
    :type source: str
    :returns: The program, which has no items if *source* holds no command.
    :rtype: ~shell_lang.ast.Program
    :raises InvalidSyntax: If *source* is not valid shell syntax.
    :raises Unsupported: If *source* uses a construct that is outside the
        supported language.
    """

    items: list[AndOr] = []
    index: int = 0

    while index < len(source):
        try:
            tree: bashlex.ast.node | str | None = bashlex.parsesingle(
                source[index:], expansionlimit=NO_EXPANSION
            )
        except bashlex.errors.ParsingError as error:
            raise InvalidSyntax(source=source, position=index + error.position)
        except NotImplementedError as error:
            raise Unsupported(source=source, position=None, construct=str(error))

        if not isinstance(tree, bashlex.ast.node):
            break

        bashlex.ast.posshifter(index).visit(tree)
        items.extend(convert_list(source, tree))
        index: int = tree.pos[1] + 1

    return Program(items=items)
