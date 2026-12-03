from dataclasses import dataclass
from enum import StrEnum

__all__: list[str] = [
    "AndOr",
    "AndOrOp",
    "Assignment",
    "DoubleQuoted",
    "Duplicate",
    "Escaped",
    "For",
    "If",
    "Literal",
    "Pipeline",
    "Program",
    "Redirect",
    "RedirectOp",
    "SimpleCommand",
    "SingleQuoted",
    "Stage",
    "Variable",
    "While",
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
class Variable:
    """
    A reference to a variable, written ``$NAME``, ``${NAME}`` or ``$?``.

    :ivar name: The name of the variable, or ``?`` for the exit status of the
        last pipeline. Its value is never split into words and never matched as
        a glob.
    :vartype name: str
    """

    name: str


@dataclass
class DoubleQuoted:
    """
    The content of a word between double quotes.

    :ivar parts: The literal text, escaped characters and variables between the
        quotes, in order. Glob characters in them have no special meaning.
    :vartype parts: list[Literal | Escaped | Variable]
    """

    parts: list[Literal | Escaped | Variable]


type WordPart = Literal | Escaped | SingleQuoted | DoubleQuoted | Variable


@dataclass
class Word:
    """
    One word of a command.

    :ivar parts: The parts that are joined, in order, to form the word.
    :vartype parts: list[WordPart]
    """

    parts: list[WordPart]


@dataclass
class Assignment:
    """
    An assignment of a value to a variable, written ``NAME=value``.

    :ivar name: The name of the variable.
    :vartype name: str
    :ivar value: The value, which has no parts if it is empty.
    :vartype value: Word
    """

    name: str
    value: Word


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


@dataclass
class SimpleCommand:
    """
    A command name with its arguments, assignments and redirections.

    :ivar assignments: The assignments written before the first word, in source
        order. With no words they set variables of the runtime, and otherwise
        they set variables for this command alone.
    :vartype assignments: list[Assignment]
    :ivar words: The words of the command, in source order. The first names the
        command.
    :vartype words: list[Word]
    :ivar redirects: The redirections of the command, in source order.
    :vartype redirects: list[Redirect | Duplicate]
    """

    assignments: list[Assignment]
    words: list[Word]
    redirects: list[Redirect | Duplicate]


@dataclass
class If:
    """
    A conditional, written ``if … then … elif … else … fi``.

    :ivar condition: The items whose exit status chooses the branch.
    :vartype condition: list[AndOr]
    :ivar then: The items run if the exit status of :attr:`condition` is zero.
    :vartype then: list[AndOr]
    :ivar otherwise: The items run if it is not zero. An ``elif`` is an
        :class:`If` here, and a missing ``else`` is no items.
    :vartype otherwise: list[AndOr]
    """

    condition: list[AndOr]
    then: list[AndOr]
    otherwise: list[AndOr]


@dataclass
class While:
    """
    A loop, written ``while … do … done`` or ``until … do … done``.

    :ivar condition: The items run before each pass of the loop.
    :vartype condition: list[AndOr]
    :ivar body: The items run on each pass.
    :vartype body: list[AndOr]
    :ivar until: :data:`True` if the loop runs while the exit status of
        :attr:`condition` is not zero, and :data:`False` if it runs while it
        is zero.
    :vartype until: bool
    """

    condition: list[AndOr]
    body: list[AndOr]
    until: bool


@dataclass
class For:
    """
    A loop over words, written ``for NAME in … do … done``.

    :ivar name: The variable that holds each value in turn.
    :vartype name: str
    :ivar items: The words whose values the loop walks, in order.
    :vartype items: list[Word]
    :ivar body: The items run for each value.
    :vartype body: list[AndOr]
    """

    name: str
    items: list[Word]
    body: list[AndOr]


type Stage = SimpleCommand | If | While | For


@dataclass
class Pipeline:
    """
    Commands joined by ``|``, each reading the output of the one before it.

    :ivar commands: The commands of the pipeline, in order. A command that is
        joined to no other is a pipeline of one, and only such a pipeline holds
        an :class:`If`, :class:`While` or :class:`For`.
    :vartype commands: list[Stage]
    """

    commands: list[Stage]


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
