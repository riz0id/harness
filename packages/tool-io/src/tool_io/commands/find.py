# Generated from TypeSpec. Do not edit.

import argparse
import re
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from functools import wraps
from pathlib import Path
from typing import Literal, Self

from sandbox import Access, Sandbox

from .. import cli
from .result import CommandResult


class Sign(StrEnum):
    PLUS = "+"
    MINUS = "-"

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        match text:
            case "+":
                return cls.PLUS
            case "-":
                return cls.MINUS
            case _:
                raise cli.UsageError(f"invalid Sign: {text}")


class ExprOperator(StrEnum):
    AND = "and"
    OR = "or"
    LIST = "list"

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        match text:
            case "and":
                return cls.AND
            case "or":
                return cls.OR
            case "list":
                return cls.LIST
            case _:
                raise cli.UsageError(f"invalid ExprOperator: {text}")


@dataclass(kw_only=True)
class Numeric:
    """+n for greater than n, -n for less than n, n for exactly n."""
    op: Sign | None = None
    n: int

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        found: re.Match[str] | None = re.fullmatch("(?P<op>(?:\\+|-))?(?P<n>[0-9]+)", text)
        if found is None:
            raise cli.UsageError(f"invalid Numeric: {text}")
        return cls(
            op=None if found.group("op") is None else Sign.from_text(found.group("op")),
            n=cli.integer(found.group("n"), 0, None, "n"),
        )

    def to_text(self: Self) -> str:
        return "".join(
            [
                "" if self.op is None else self.op.value,
                str(self.n),
            ]
        )


@dataclass(kw_only=True)
class Fprintf:
    file: str
    format: str


@dataclass(kw_only=True)
class FindOperands:
    starting_point: list[str] = field(default_factory=list)
    """Root of a directory tree to search."""
    expression: Expr | None = None
    """What to match and what to do with each match."""


@dataclass(kw_only=True)
class ExecEach:
    args: list[str]


@dataclass(kw_only=True)
class ExecBatch:
    args: list[str]


Exec = ExecEach | ExecBatch


@dataclass(kw_only=True)
class ExprParen:
    expr: Expr


@dataclass(kw_only=True)
class ExprNot:
    expr: Expr


@dataclass(kw_only=True)
class ExprAmin:
    """File was last accessed less than, more than or exactly n minutes ago."""
    value: Numeric


@dataclass(kw_only=True)
class ExprMtime:
    """File's data was last modified less than, more than or exactly n*24 hours ago."""
    value: Numeric


@dataclass(kw_only=True)
class ExprName:
    """Base of file name matches shell pattern pattern."""
    value: str


@dataclass(kw_only=True)
class ExprEmpty:
    """File is empty and is either a regular file or a directory."""


@dataclass(kw_only=True)
class ExprType:
    """File is of type c."""
    value: list[str]


@dataclass(kw_only=True)
class ExprNewerXy:
    """Succeeds if timestamp X of the file being considered is newer than timestamp Y of the file reference."""
    x: Literal["a", "B", "c", "m"]
    y: Literal["a", "B", "c", "m"]
    value: str


@dataclass(kw_only=True)
class ExprMaxdepth:
    """Descend at most levels levels of directories below the starting-points."""
    value: int


@dataclass(kw_only=True)
class ExprFiles0From:
    """Read the starting points from file instead of getting them on the command line."""
    value: str


@dataclass(kw_only=True)
class ExprPrint:
    """True; print the full file name on the standard output, followed by a newline."""


@dataclass(kw_only=True)
class ExprExec:
    """Execute command; true if 0 status is returned."""
    value: Exec


@dataclass(kw_only=True)
class ExprFprintf:
    """True; like -printf but write to file like -fprint."""
    value: Fprintf


@dataclass(kw_only=True)
class ExprAnd:
    left: Expr
    right: Expr
    explicit: bool


@dataclass(kw_only=True)
class ExprOr:
    left: Expr
    right: Expr


@dataclass(kw_only=True)
class ExprList:
    left: Expr
    right: Expr


Expr = ExprParen | ExprNot | ExprAmin | ExprMtime | ExprName | ExprEmpty | ExprType | ExprNewerXy | ExprMaxdepth | ExprFiles0From | ExprPrint | ExprExec | ExprFprintf | ExprAnd | ExprOr | ExprList


EXPRESSION: cli.Grammar[Expr] = cli.Grammar(
    atoms=(
        cli.Atom(words=("-amin",), arity=1, build=lambda values, variant: ExprAmin(value=Numeric.from_text(values[0]))),
        cli.Atom(words=("-mtime",), arity=1, build=lambda values, variant: ExprMtime(value=Numeric.from_text(values[0]))),
        cli.Atom(words=("-name",), arity=1, build=lambda values, variant: ExprName(value=values[0])),
        cli.Atom(words=("-empty",), arity=0, build=lambda values, variant: ExprEmpty()),
        cli.Atom(words=("-type",), arity=1, build=lambda values, variant: ExprType(value=[item for item in values[0].split(",")])),
        cli.Atom(words=("-neweraa",), arity=1, build=lambda values, variant: ExprNewerXy(x="a", y="a", value=values[0])),
        cli.Atom(words=("-neweraB",), arity=1, build=lambda values, variant: ExprNewerXy(x="a", y="B", value=values[0])),
        cli.Atom(words=("-newerac",), arity=1, build=lambda values, variant: ExprNewerXy(x="a", y="c", value=values[0])),
        cli.Atom(words=("-neweram",), arity=1, build=lambda values, variant: ExprNewerXy(x="a", y="m", value=values[0])),
        cli.Atom(words=("-newerBa",), arity=1, build=lambda values, variant: ExprNewerXy(x="B", y="a", value=values[0])),
        cli.Atom(words=("-newerBB",), arity=1, build=lambda values, variant: ExprNewerXy(x="B", y="B", value=values[0])),
        cli.Atom(words=("-newerBc",), arity=1, build=lambda values, variant: ExprNewerXy(x="B", y="c", value=values[0])),
        cli.Atom(words=("-newerBm",), arity=1, build=lambda values, variant: ExprNewerXy(x="B", y="m", value=values[0])),
        cli.Atom(words=("-newerca",), arity=1, build=lambda values, variant: ExprNewerXy(x="c", y="a", value=values[0])),
        cli.Atom(words=("-newercB",), arity=1, build=lambda values, variant: ExprNewerXy(x="c", y="B", value=values[0])),
        cli.Atom(words=("-newercc",), arity=1, build=lambda values, variant: ExprNewerXy(x="c", y="c", value=values[0])),
        cli.Atom(words=("-newercm",), arity=1, build=lambda values, variant: ExprNewerXy(x="c", y="m", value=values[0])),
        cli.Atom(words=("-newerma",), arity=1, build=lambda values, variant: ExprNewerXy(x="m", y="a", value=values[0])),
        cli.Atom(words=("-newermB",), arity=1, build=lambda values, variant: ExprNewerXy(x="m", y="B", value=values[0])),
        cli.Atom(words=("-newermc",), arity=1, build=lambda values, variant: ExprNewerXy(x="m", y="c", value=values[0])),
        cli.Atom(words=("-newermm",), arity=1, build=lambda values, variant: ExprNewerXy(x="m", y="m", value=values[0])),
        cli.Atom(words=("-maxdepth",), arity=1, build=lambda values, variant: ExprMaxdepth(value=cli.integer(values[0], 0, None, "maxdepth"))),
        cli.Atom(words=("-files0-from",), arity=1, build=lambda values, variant: ExprFiles0From(value=values[0])),
        cli.Atom(words=("-print",), arity=0, build=lambda values, variant: ExprPrint()),
        cli.Atom(words=("-exec",), arity=0, closers=((";",), ("{}", "+")), build=lambda values, variant: ExprExec(value=(ExecEach(args=values) if variant == 0 else ExecBatch(args=values)))),
        cli.Atom(words=("-fprintf",), arity=2, build=lambda values, variant: ExprFprintf(value=Fprintf(file=values[0], format=values[1]))),
    ),
    operators=(
        cli.Operator(words=("-a", "-and"), precedence=3, implied=True, build=lambda left, right, explicit: ExprAnd(left=left, right=right, explicit=explicit)),
        cli.Operator(words=("-o", "-or"), precedence=2, implied=False, build=lambda left, right, explicit: ExprOr(left=left, right=right)),
        cli.Operator(words=(",",), precedence=1, implied=False, build=lambda left, right, explicit: ExprList(left=left, right=right)),
    ),
    prefixes=(
        cli.Prefix(words=("!", "-not"), build=lambda expr: ExprNot(expr=expr)),
    ),
    group_open="(",
    group_close=")",
    group=lambda expr: ExprParen(expr=expr),
)


def render_expression(node: Expr) -> list[str]:
    match node:
        case ExprParen(expr=inner):
            return ["(", *render_expression(inner), ")"]
        case ExprNot(expr=inner):
            return ["!", *render_expression(inner)]
        case ExprAnd(left=left, right=right, explicit=explicit):
            return [*render_expression(left), *(["-a"] if explicit else []), *render_expression(right)]
        case ExprOr(left=left, right=right):
            return [*render_expression(left), "-o", *render_expression(right)]
        case ExprList(left=left, right=right):
            return [*render_expression(left), ",", *render_expression(right)]
        case ExprAmin(value=value):
            return ["-amin", value.to_text()]
        case ExprMtime(value=value):
            return ["-mtime", value.to_text()]
        case ExprName(value=value):
            return ["-name", value]
        case ExprEmpty():
            return ["-empty"]
        case ExprType(value=value):
            return ["-type", ",".join(item for item in value)]
        case ExprNewerXy(x=x, y=y, value=value):
            return [f"-newer{x}{y}", value]
        case ExprMaxdepth(value=value):
            return ["-maxdepth", str(value)]
        case ExprFiles0From(value=value):
            return ["-files0-from", value]
        case ExprPrint():
            return ["-print"]
        case ExprExec(value=ExecEach(args=args)):
            return ["-exec", *args, ";"]
        case ExprExec(value=ExecBatch(args=args)):
            return ["-exec", *args, "{}", "+"]
        case ExprFprintf(value=value):
            return ["-fprintf", value.file, value.format]


FIND_FLAGS: tuple[cli.Flag, ...] = (
    cli.Flag(spellings=("-P",), takes="none", implicit=None),
    cli.Flag(spellings=("-L",), takes="none", implicit=None),
    cli.Flag(spellings=("-H",), takes="none", implicit=None),
    cli.Flag(spellings=("-D",), takes="required", implicit=None),
    cli.Flag(spellings=("-O",), takes="adjacent", implicit=None),
)


@dataclass(kw_only=True)
class FindOptions:
    never_follow: bool | None = None
    """Never follow symbolic links.  This is the default behaviour."""
    follow: bool | None = None
    """Follow symbolic links."""
    follow_cmdline: bool | None = None
    """Do not follow symbolic links, except while processing the command line arguments."""
    debug: list[str] = field(default_factory=list)
    """Print diagnostic information."""
    optimise: int | None = None
    """Enables query optimisation."""


@dataclass(kw_only=True)
class FindInvocation:
    options: FindOptions
    form: FindOperands
    notes: list[str] = field(default_factory=list)


def build_find_parser() -> cli.Parser:
    parser: cli.Parser = cli.Parser(prog="find")
    parser.add_argument("-P", dest="never_follow", action="store_const", const=True, default=None)
    parser.add_argument("-L", dest="follow", action="store_const", const=True, default=None)
    parser.add_argument("-H", dest="follow_cmdline", action="store_const", const=True, default=None)
    parser.add_argument("-D", dest="debug", action="extend", type=lambda text: [item for item in text.split(",")], default=None)
    parser.add_argument("-O", dest="optimise", type=lambda text: cli.integer(text, 0, 3, "optimise"), default=None)
    parser.add_argument("starting_point", nargs="*")
    return parser


def parse_find(argv: Sequence[str]) -> FindInvocation:
    head: tuple[list[str], list[str]] = cli.split_head(argv, FIND_FLAGS)
    namespace: argparse.Namespace = build_find_parser().parse_args(cli.normalize(head[0], FIND_FLAGS))
    options: FindOptions = FindOptions(
        never_follow=namespace.never_follow,
        follow=namespace.follow,
        follow_cmdline=namespace.follow_cmdline,
        debug=namespace.debug or [],
        optimise=namespace.optimise,
    )
    expression: Expr | None = None if len(head[1]) == 0 else cli.parse_expression(head[1], 0, EXPRESSION)
    form: FindOperands = FindOperands(starting_point=namespace.starting_point, expression=expression)
    if form.expression is not None and cli.has_node(form.expression, ExprFiles0From) and bool(form.starting_point):
        raise cli.UsageError("files0-from conflicts with starting-point")
    return FindInvocation(options=options, form=form, notes=namespace.notes)


def render_find(invocation: FindInvocation) -> list[str]:
    argv: list[str] = []
    options: FindOptions = invocation.options
    if options.never_follow:
        argv.append("-P")
    if options.follow:
        argv.append("-L")
    if options.follow_cmdline:
        argv.append("-H")
    if options.debug:
        argv.append(cli.attached("-D", ",".join(item for item in options.debug)))
    if options.optimise is not None:
        argv.append(cli.attached("-O", str(options.optimise)))
    form: FindOperands = invocation.form
    argv.extend(form.starting_point)
    if form.expression is not None:
        argv.extend(render_expression(form.expression))
    return argv


def check_fprintf(sandbox: Sandbox, value: Fprintf) -> None:
    sandbox.check(Path(value.file), Access.WRITE)


def check_find_operands(sandbox: Sandbox, value: FindOperands) -> None:
    for item in value.starting_point:
        sandbox.check(Path(item), Access.READ)
    if value.expression is not None:
        check_expr(sandbox, value.expression)


def check_expr(sandbox: Sandbox, node: Expr) -> None:
    match node:
        case ExprParen(expr=inner):
            check_expr(sandbox, inner)
        case ExprNot(expr=inner):
            check_expr(sandbox, inner)
        case ExprAnd(left=left, right=right):
            check_expr(sandbox, left)
            check_expr(sandbox, right)
        case ExprOr(left=left, right=right):
            check_expr(sandbox, left)
            check_expr(sandbox, right)
        case ExprList(left=left, right=right):
            check_expr(sandbox, left)
            check_expr(sandbox, right)
        case ExprNewerXy(value=value):
            sandbox.check(Path(value), Access.READ)
        case ExprFiles0From(value=value):
            sandbox.check(Path(value), Access.READ)
        case ExprFprintf(value=value):
            check_fprintf(sandbox, value)


def check_find(sandbox: Sandbox, invocation: FindInvocation) -> None:
    check_find_operands(sandbox, invocation.form)


class Find(ABC):
    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__ and not getattr(cls.__dict__["run"], "__isabstractmethod__", False):
            setattr(cls, "run", checked_find(cls.__dict__["run"]))

    @abstractmethod
    def run(self: Self, invocation: FindInvocation) -> CommandResult: ...


def checked_find(run: Callable[[Find, FindInvocation], CommandResult]) -> Callable[[Find, FindInvocation], CommandResult]:
    @wraps(run)
    def checked(self: Find, invocation: FindInvocation) -> CommandResult:
        check_find(self.sandbox, invocation)
        return run(self, invocation)

    return checked
