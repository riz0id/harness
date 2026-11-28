from dataclasses import dataclass

from shell_lang.scopes import Binding


@dataclass
class FunctionRef:
    binding: Binding


@dataclass
class CommandRef:
    name: str


@dataclass
class VariableRef:
    binding: Binding
    assigns: bool


@dataclass
class EnvRef:
    name: str
    assigns: bool


@dataclass
class Literal:
    text: str


@dataclass
class SingleQuoted:
    text: str


@dataclass
class DoubleQuoted:
    parts: list[Word]


@dataclass
class Concat:
    parts: list[Word]


@dataclass
class Variable:
    ref: VariableRef | EnvRef | None


@dataclass
class Special:
    name: str


@dataclass
class Param:
    name: str
    op: str
    word: Word | None
    ref: VariableRef | EnvRef | None


@dataclass
class Arith:
    text: str
    variables: list[Variable]


@dataclass
class Subst:
    script: Script


type Word = (
    Literal
    | SingleQuoted
    | DoubleQuoted
    | Concat
    | Variable
    | Special
    | Param
    | Arith
    | Subst
)


@dataclass
class Here:
    delimiter: str
    body: str
    expand: bool
    parts: list[Word]


@dataclass
class Redirect:
    fd: int
    op: str
    target: Word | Here


@dataclass
class Dup:
    fd: int
    op: str
    target: int


@dataclass
class Assign:
    ref: VariableRef | EnvRef
    value: Word | None


@dataclass
class Simple:
    command: FunctionRef | CommandRef | None
    args: list[Word]
    redirects: list[Redirect | Dup]
    assigns: list[Assign]


@dataclass
class Grouping:
    body: Script


@dataclass
class Group:
    body: Script


@dataclass
class Function:
    binding: Binding
    body: Script


@dataclass
class Clause:
    condition: Script
    body: Script


@dataclass
class If:
    clauses: list[Clause]
    otherwise: Script | None


@dataclass
class For:
    ref: VariableRef
    words: list[Word] | None
    body: Script


@dataclass
class While:
    condition: Script
    body: Script


@dataclass
class Until:
    condition: Script
    body: Script


@dataclass
class Arm:
    patterns: list[Word]
    body: Script


@dataclass
class Case:
    word: Word
    arms: list[Arm]


@dataclass
class Test:
    items: list[Word]


type Command = (
    Simple | Grouping | Group | Function | If | For | While | Until | Case | Test
)


@dataclass
class Pipeline:
    commands: list[Command]
    negate: bool


@dataclass
class Statement:
    pipelines: list[Pipeline]
    operators: list[str]
    background: bool


@dataclass
class Script:
    statements: list[Statement]
