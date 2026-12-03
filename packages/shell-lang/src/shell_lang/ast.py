from dataclasses import dataclass
from enum import StrEnum

from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat

__all__: list[str] = [
    "AndOr",
    "AndOrOp",
    "Command",
    "DoubleQuoted",
    "Duplicate",
    "Escaped",
    "Literal",
    "Pipeline",
    "Program",
    "Redirect",
    "RedirectOp",
    "SimpleCommand",
    "SingleQuoted",
    "Word",
    "WordPart",
]


class RedirectOp(StrEnum):
    """
    The operators that redirect a descriptor of a command to or from a file.
    """

    INPUT = "<"
    """Open the file for reading."""
    OUTPUT = ">"
    """Open the file for writing, creating it or emptying it."""
    APPEND = ">>"
    """Open the file for writing at its end, creating it if it does not exist."""


class AndOrOp(StrEnum):
    """
    The operators that run a pipeline depending on the exit status of the
    pipelines before it.
    """

    AND = "&&"
    """Run the pipeline if the exit status so far is zero."""
    OR = "||"
    """Run the pipeline if the exit status so far is not zero."""


@dataclass
class Literal:
    """
    Text of a word that is not quoted.

    :ivar text: The text as written. Glob characters in it keep their special
        meaning.
    :vartype text: str
    """

    text: str


@dataclass
class Escaped:
    """
    A character of a word that follows a backslash.

    :ivar text: The character, without the backslash. It has no special meaning.
    :vartype text: str
    """

    text: str


@dataclass
class SingleQuoted:
    """
    Text of a word between single quotes.

    :ivar text: The text between the quotes, taken exactly as written.
    :vartype text: str
    """

    text: str


@dataclass
class DoubleQuoted:
    """
    The content of a word between double quotes.

    :ivar parts: The literal text and escaped characters between the quotes, in
        order. Glob characters in them have no special meaning.
    :vartype parts: list[Literal | Escaped]
    """

    parts: list[Literal | Escaped]


type WordPart = Literal | Escaped | SingleQuoted | DoubleQuoted


@dataclass
class Word:
    """
    One word of a command.

    :ivar parts: The parts that are joined, in order, to form the word.
    :vartype parts: list[WordPart]
    """

    parts: list[WordPart]


@dataclass
class Redirect:
    """
    A redirection of a descriptor of a command to or from a file.

    :ivar descriptor: The descriptor redirected, or :data:`None` if the source
        gives no number, in which case the operator decides it.
    :vartype descriptor: int | None
    :ivar op: The operator of the redirection.
    :vartype op: RedirectOp
    :ivar target: The word naming the file.
    :vartype target: Word
    """

    descriptor: int | None
    op: RedirectOp
    target: Word


@dataclass
class Duplicate:
    """
    A redirection that makes one output descriptor of a command a copy of
    another, as ``2>&1`` does.

    :ivar descriptor: The descriptor that becomes the copy.
    :vartype descriptor: int
    :ivar target: The descriptor that is copied.
    :vartype target: int
    """

    descriptor: int
    target: int


type Command = Cat | Chmod | Cp | Grep | Ls | Mv | Rg | Stat


@dataclass
class SimpleCommand:
    """
    A command name with its arguments and redirections.

    :ivar words: The words of the command, in source order. The first names the
        command.
    :vartype words: list[Word]
    :ivar command: The arguments of the command, parsed from the words after
        the first with their quoting removed, or :data:`None` if the first
        word does not name a command of :mod:`commands.spec` or there are no
        words.
    :vartype command: Command | None
    :ivar redirects: The redirections of the command, in source order.
    :vartype redirects: list[Redirect | Duplicate]
    """

    words: list[Word]
    command: Command | None
    redirects: list[Redirect | Duplicate]


@dataclass
class Pipeline:
    """
    Commands joined by ``|``, each reading the output of the one before it.

    :ivar commands: The commands of the pipeline, in order. A command that is
        joined to no other is a pipeline of one.
    :vartype commands: list[SimpleCommand]
    """

    commands: list[SimpleCommand]


@dataclass
class AndOr:
    """
    Pipelines joined by ``&&`` and ``||``, evaluated from left to right.

    :ivar first: The pipeline that is always run.
    :vartype first: Pipeline
    :ivar rest: Each later pipeline, with the operator that joins it to the
        pipelines before it.
    :vartype rest: list[tuple[AndOrOp, Pipeline]]
    """

    first: Pipeline
    rest: list[tuple[AndOrOp, Pipeline]]


@dataclass
class Program:
    """
    A whole source text.

    :ivar items: The items of the source that ``;`` separates, in order.
    :vartype items: list[AndOr]
    """

    items: list[AndOr]
