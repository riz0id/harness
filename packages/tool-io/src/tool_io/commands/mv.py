# Generated from TypeSpec. Do not edit.

import argparse
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import wraps
from pathlib import Path
from typing import Self

from sandbox import Access, Sandbox

from .. import cli
from .coreutils import Backup, MoveInto, MoveIntoTarget, Rename, Update, check_move_into, check_move_into_target, check_rename
from .result import CommandResult


MV_FLAGS: tuple[cli.Flag, ...] = (
    cli.Flag(spellings=("--backup",), takes="optional", implicit="existing"),
    cli.Flag(spellings=("-b",), takes="none", implicit=None),
    cli.Flag(spellings=("-S", "--suffix"), takes="required", implicit=None),
    cli.Flag(spellings=("--update",), takes="optional", implicit="older"),
    cli.Flag(spellings=("-u",), takes="none", implicit=None),
    cli.Flag(spellings=("-t", "--target-directory"), takes="required", implicit=None),
    cli.Flag(spellings=("-T", "--no-target-directory"), takes="none", implicit=None),
    cli.Flag(spellings=("--debug",), takes="none", implicit=None),
    cli.Flag(spellings=("--strip-trailing-slashes",), takes="none", implicit=None),
    cli.Flag(spellings=("-v", "--verbose"), takes="none", implicit=None),
    cli.Flag(spellings=("--help",), takes="none", implicit=None),
    cli.Flag(spellings=("--version",), takes="none", implicit=None),
    cli.Flag(spellings=("--exchange",), takes="none", implicit=None),
    cli.Flag(spellings=("-f", "--force"), takes="none", implicit=None),
    cli.Flag(spellings=("-i", "--interactive"), takes="none", implicit=None),
    cli.Flag(spellings=("-n", "--no-clobber"), takes="none", implicit=None),
    cli.Flag(spellings=("--no-copy",), takes="none", implicit=None),
    cli.Flag(spellings=("-Z", "--context"), takes="none", implicit=None),
)


MV_FORMS: tuple[cli.Form[Rename | MoveInto | MoveIntoTarget], ...] = (
    cli.Form(name="Rename", slots=(cli.Slot(minimum=1, maximum=1), cli.Slot(minimum=1, maximum=1)), build=lambda slots: Rename(source=slots[0][0], dest=slots[1][0]), requires=None),
    cli.Form(name="MoveInto", slots=(cli.Slot(minimum=1, maximum=None), cli.Slot(minimum=1, maximum=1)), build=lambda slots: MoveInto(source=slots[0], directory=slots[1][0]), requires=None),
    cli.Form(name="MoveIntoTarget", slots=(cli.Slot(minimum=1, maximum=None),), build=lambda slots: MoveIntoTarget(source=slots[0]), requires=lambda options: options.target_directory is not None),
)


@dataclass(kw_only=True)
class MvOptions:
    backup: Backup | None = None
    """make a backup of each existing destination file"""
    backup_simple: bool | None = None
    """like --backup but does not accept an argument"""
    suffix: str | None = None
    """override the usual backup suffix"""
    update: Update | None = None
    """control which existing files are updated"""
    update_older: bool | None = None
    """equivalent to --update[=older]."""
    target_directory: str | None = None
    """all SOURCE arguments go into DIRECTORY"""
    no_target_directory: bool | None = None
    """treat DEST as a normal file"""
    debug: bool | None = None
    """explain how a file is copied.  Implies -v"""
    strip_trailing_slashes: bool | None = None
    """remove any trailing slashes from each SOURCE argument"""
    verbose: bool | None = None
    """explain what is being done"""
    help: bool | None = None
    """display this help and exit"""
    version: bool | None = None
    """output version information and exit"""
    exchange: bool | None = None
    """exchange source and destination"""
    force: bool | None = None
    """do not prompt before overwriting"""
    interactive: bool | None = None
    """prompt before overwrite"""
    no_clobber: bool | None = None
    """do not overwrite an existing file"""
    no_copy: bool | None = None
    """do not copy if renaming fails"""
    context: bool | None = None
    """set SELinux security context of destination file to default type"""


@dataclass(kw_only=True)
class MvInvocation:
    options: MvOptions
    form: Rename | MoveInto | MoveIntoTarget
    notes: list[str] = field(default_factory=list)


def build_mv_parser() -> cli.Parser:
    parser: cli.Parser = cli.Parser(prog="mv")
    parser.add_argument("--backup", dest="backup", nargs="?", const=(lambda text: Backup.from_text(text))("existing"), type=lambda text: Backup.from_text(text), default=None)
    parser.add_argument("-b", dest="backup_simple", action="store_const", const=True, default=None)
    parser.add_argument("-S", "--suffix", dest="suffix", type=lambda text: text, default=None)
    parser.add_argument("--update", dest="update", nargs="?", const=(lambda text: Update.from_text(text))("older"), type=lambda text: Update.from_text(text), default=None)
    parser.add_argument("-u", dest="update_older", action="store_const", const=True, default=None)
    parser.add_argument("-t", "--target-directory", dest="target_directory", type=lambda text: text, default=None)
    parser.add_argument("-T", "--no-target-directory", dest="no_target_directory", action="store_const", const=True, default=None)
    parser.add_argument("--debug", dest="debug", action="store_const", const=True, default=None)
    parser.add_argument("--strip-trailing-slashes", dest="strip_trailing_slashes", action="store_const", const=True, default=None)
    parser.add_argument("-v", "--verbose", dest="verbose", action="store_const", const=True, default=None)
    parser.add_argument("--help", dest="help", action="store_const", const=True, default=None)
    parser.add_argument("--version", dest="version", action="store_const", const=True, default=None)
    parser.add_argument("--exchange", dest="exchange", action="store_const", const=True, default=None)
    parser.add_argument("-f", "--force", dest="force", action="store_const", const=True, default=None)
    parser.add_argument("-i", "--interactive", dest="interactive", action="store_const", const=True, default=None)
    parser.add_argument("-n", "--no-clobber", dest="no_clobber", action="store_const", const=True, default=None)
    parser.add_argument("--no-copy", dest="no_copy", action="store_const", const=True, default=None)
    parser.add_argument("-Z", "--context", dest="context", action="store_const", const=True, default=None)
    parser.add_argument("operands", nargs="*")
    return parser


def parse_mv(argv: Sequence[str]) -> MvInvocation:
    namespace: argparse.Namespace = build_mv_parser().parse_intermixed_args(cli.normalize(argv, MV_FLAGS))
    options: MvOptions = MvOptions(
        backup=namespace.backup,
        backup_simple=namespace.backup_simple,
        suffix=namespace.suffix,
        update=namespace.update,
        update_older=namespace.update_older,
        target_directory=namespace.target_directory,
        no_target_directory=namespace.no_target_directory,
        debug=namespace.debug,
        strip_trailing_slashes=namespace.strip_trailing_slashes,
        verbose=namespace.verbose,
        help=namespace.help,
        version=namespace.version,
        exchange=namespace.exchange,
        force=namespace.force,
        interactive=namespace.interactive,
        no_clobber=namespace.no_clobber,
        no_copy=namespace.no_copy,
        context=namespace.context,
    )
    form: Rename | MoveInto | MoveIntoTarget = cli.select_form(MV_FORMS, namespace.operands, options)
    return MvInvocation(options=options, form=form, notes=namespace.notes)


def render_mv(invocation: MvInvocation) -> list[str]:
    argv: list[str] = []
    options: MvOptions = invocation.options
    if options.backup is not None:
        argv.append(cli.attached("--backup", options.backup.value))
    if options.backup_simple:
        argv.append("-b")
    if options.suffix is not None:
        argv.append(cli.attached("--suffix", options.suffix))
    if options.update is not None:
        argv.append(cli.attached("--update", options.update.value))
    if options.update_older:
        argv.append("-u")
    if options.target_directory is not None:
        argv.append(cli.attached("--target-directory", options.target_directory))
    if options.no_target_directory:
        argv.append("--no-target-directory")
    if options.debug:
        argv.append("--debug")
    if options.strip_trailing_slashes:
        argv.append("--strip-trailing-slashes")
    if options.verbose:
        argv.append("--verbose")
    if options.help:
        argv.append("--help")
    if options.version:
        argv.append("--version")
    if options.exchange:
        argv.append("--exchange")
    if options.force:
        argv.append("--force")
    if options.interactive:
        argv.append("--interactive")
    if options.no_clobber:
        argv.append("--no-clobber")
    if options.no_copy:
        argv.append("--no-copy")
    if options.context:
        argv.append("--context")
    form: Rename | MoveInto | MoveIntoTarget = invocation.form
    if isinstance(form, Rename):
        argv.append(form.source)
        argv.append(form.dest)
    elif isinstance(form, MoveInto):
        argv.extend(form.source)
        argv.append(form.directory)
    elif isinstance(form, MoveIntoTarget):
        argv.extend(form.source)
    return argv


def check_mv(sandbox: Sandbox, invocation: MvInvocation) -> None:
    options: MvOptions = invocation.options
    if options.target_directory is not None:
        sandbox.check(Path(options.target_directory), Access.WRITE)
    form: Rename | MoveInto | MoveIntoTarget = invocation.form
    if isinstance(form, Rename):
        check_rename(sandbox, form)
    elif isinstance(form, MoveInto):
        check_move_into(sandbox, form)
    elif isinstance(form, MoveIntoTarget):
        check_move_into_target(sandbox, form)


class Mv(ABC):
    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__ and not getattr(cls.__dict__["run"], "__isabstractmethod__", False):
            setattr(cls, "run", checked_mv(cls.__dict__["run"]))

    @abstractmethod
    def run(self: Self, invocation: MvInvocation) -> CommandResult: ...


def checked_mv(run: Callable[[Mv, MvInvocation], CommandResult]) -> Callable[[Mv, MvInvocation], CommandResult]:
    @wraps(run)
    def checked(self: Mv, invocation: MvInvocation) -> CommandResult:
        check_mv(self.sandbox, invocation)
        return run(self, invocation)

    return checked
