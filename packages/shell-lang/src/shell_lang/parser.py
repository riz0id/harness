import bashlex
import bashlex.ast
import bashlex.errors
import click
from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat

from shell_lang.ast import (
    AndOr,
    AndOrOp,
    Command,
    Duplicate,
    Pipeline,
    Program,
    Redirect,
    RedirectOp,
    SimpleCommand,
    Word,
)
from shell_lang.errors import InvalidArguments, InvalidSyntax, Unsupported
from shell_lang.word import parse_word, unquote

__all__: list[str] = ["parse"]

COMMANDS: dict[str, type[Command]] = {
    "cat": Cat,
    "chmod": Chmod,
    "cp": Cp,
    "grep": Grep,
    "ls": Ls,
    "mv": Mv,
    "rg": Rg,
    "stat": Stat,
}
REDIRECT_OPS: dict[str, RedirectOp] = {op.value: op for op in RedirectOp}
AND_OR_OPS: dict[str, AndOrOp] = {op.value: op for op in AndOrOp}
SEPARATORS: frozenset[str] = frozenset({";", "\n"})
DUPLICATE_OUTPUT: str = ">&"
STANDARD_OUTPUT: int = 1
NO_EXPANSION: int = -1


def unsupported(source: str, node: bashlex.ast.node, construct: str) -> Unsupported:
    return Unsupported(source=source, position=node.pos[0], construct=construct)


def convert_redirect(source: str, node: bashlex.ast.node) -> Redirect | Duplicate:
    descriptor: int | str | None = node.input
    output: bashlex.ast.node | int | str = node.output

    if node.heredoc is not None:
        raise unsupported(source, node, "here-document")

    if isinstance(descriptor, str):
        raise unsupported(source, node, f"redirection of {descriptor}")

    if node.type == DUPLICATE_OUTPUT and isinstance(output, int):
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


def parse_command(
    source: str, node: bashlex.ast.node, words: list[Word]
) -> Command | None:
    if len(words) == 0:
        return None

    name: str = unquote(words[0])

    if name not in COMMANDS:
        return None

    try:
        return COMMANDS[name].parse([unquote(word) for word in words[1:]])
    except click.ClickException as error:
        raise InvalidArguments(
            source=source,
            position=node.pos[0],
            command=name,
            message=error.format_message(),
        )


def convert_command(source: str, node: bashlex.ast.node) -> SimpleCommand:
    words: list[Word] = []
    redirects: list[Redirect | Duplicate] = []

    for part in node.parts:
        match part.kind:
            case "word":
                words.append(parse_word(source, part.pos[0], part.pos[1]))
            case "redirect":
                redirects.append(convert_redirect(source, part))
            case kind:
                raise unsupported(source, part, kind)

    return SimpleCommand(
        words=words,
        command=parse_command(source, node, words),
        redirects=redirects,
    )


def convert_pipeline(source: str, node: bashlex.ast.node) -> Pipeline:
    match node.kind:
        case "command":
            return Pipeline(commands=[convert_command(source, node)])
        case "pipeline":
            commands: list[SimpleCommand] = []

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
    command may redirect a descriptor with ``<``, ``>`` and ``>>``, and
    duplicate an output descriptor as ``2>&1`` does. Words keep their quoting,
    as :func:`~shell_lang.word.parse_word` describes. A comment is ignored.

    The first word of a command names it, with its quoting removed. If the
    name is one of ``cat``, ``chmod``, ``cp``, ``grep``, ``ls``, ``mv``, ``rg``
    and ``stat``, the words after it are parsed, with their quoting removed, by
    the class of :mod:`commands.spec` for that command. Any other command is
    kept as its words alone.

    :param source: The source to parse.
    :type source: str
    :returns: The program, which has no items if *source* holds no command.
    :rtype: ~shell_lang.ast.Program
    :raises InvalidSyntax: If *source* is not valid shell syntax.
    :raises InvalidArguments: If the arguments of a command of
        :mod:`commands.spec` are not ones the command accepts.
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
