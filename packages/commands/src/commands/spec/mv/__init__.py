# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class MvBackup(StrEnum):
    NONE = "none"
    OFF = "off"
    NUMBERED = "numbered"
    T = "t"
    EXISTING = "existing"
    NIL = "nil"
    SIMPLE = "simple"
    NEVER = "never"


class MvUpdate(StrEnum):
    ALL = "all"
    NONE = "none"
    NONE_FAIL = "none-fail"
    OLDER = "older"


class MvField(StrEnum):
    BACKUP_CONTROL = "backup_control"
    """Make a backup of each existing destination file, using this version control method."""
    BACKUP = "backup"
    """Make a backup of each existing destination file."""
    DEBUG = "debug"
    """Explain how a file is copied. Implies `-v`."""
    EXCHANGE = "exchange"
    """Exchange source and destination."""
    FORCE = "force"
    """Do not prompt before overwriting."""
    INTERACTIVE = "interactive"
    """Prompt before overwrite."""
    NO_CLOBBER = "no_clobber"
    """Do not overwrite an existing file."""
    NO_COPY = "no_copy"
    """Do not copy if renaming fails."""
    STRIP_TRAILING_SLASHES = "strip_trailing_slashes"
    """Remove any trailing slashes from each source."""
    SUFFIX = "suffix"
    """Override the usual backup suffix."""
    TARGET_DIRECTORY = "target_directory"
    """Move all sources into this directory."""
    NO_TARGET_DIRECTORY = "no_target_directory"
    """Treat the destination as a normal file."""
    UPDATE_MODE = "update_mode"
    """Control which existing files are updated."""
    UPDATE = "update"
    """Equivalent to `--update=older`."""
    VERBOSE = "verbose"
    """Explain what is being done."""
    CONTEXT = "context"
    """Set the SELinux security context of the destination file to the default type."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    SOURCES = "sources"
    """The files to move."""
    DEST = "dest"
    """The name to rename one source to, or the directory to move the sources into. Absent when `-t` is given."""


@dataclass(kw_only=True)
class Mv:
    """Rename or move files, as GNU coreutils `mv` does."""

    backup_control: MvBackup | None = field(
        default=None, metadata={"long_names": ["--backup"]}
    )
    """Make a backup of each existing destination file, using this version control method."""
    backup: bool = field(default=False, metadata={"short_names": ["-b"]})
    """Make a backup of each existing destination file."""
    debug: bool = field(default=False, metadata={"long_names": ["--debug"]})
    """Explain how a file is copied. Implies `-v`."""
    exchange: bool = field(default=False, metadata={"long_names": ["--exchange"]})
    """Exchange source and destination."""
    force: bool = field(
        default=False, metadata={"long_names": ["--force"], "short_names": ["-f"]}
    )
    """Do not prompt before overwriting."""
    interactive: bool = field(
        default=False, metadata={"long_names": ["--interactive"], "short_names": ["-i"]}
    )
    """Prompt before overwrite."""
    no_clobber: bool = field(
        default=False, metadata={"long_names": ["--no-clobber"], "short_names": ["-n"]}
    )
    """Do not overwrite an existing file."""
    no_copy: bool = field(default=False, metadata={"long_names": ["--no-copy"]})
    """Do not copy if renaming fails."""
    strip_trailing_slashes: bool = field(
        default=False, metadata={"long_names": ["--strip-trailing-slashes"]}
    )
    """Remove any trailing slashes from each source."""
    suffix: str | None = field(
        default=None, metadata={"long_names": ["--suffix"], "short_names": ["-S"]}
    )
    """Override the usual backup suffix."""
    target_directory: Path | None = field(
        default=None,
        metadata={"long_names": ["--target-directory"], "short_names": ["-t"]},
    )
    """Move all sources into this directory."""
    no_target_directory: bool = field(
        default=False,
        metadata={"long_names": ["--no-target-directory"], "short_names": ["-T"]},
    )
    """Treat the destination as a normal file."""
    update_mode: MvUpdate | None = field(
        default=None, metadata={"long_names": ["--update"]}
    )
    """Control which existing files are updated."""
    update: bool = field(default=False, metadata={"short_names": ["-u"]})
    """Equivalent to `--update=older`."""
    verbose: bool = field(
        default=False, metadata={"long_names": ["--verbose"], "short_names": ["-v"]}
    )
    """Explain what is being done."""
    context: bool = field(
        default=False, metadata={"long_names": ["--context"], "short_names": ["-Z"]}
    )
    """Set the SELinux security context of the destination file to the default type."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    sources: list[Path] = field(metadata={"min_items": 1})
    """The files to move."""
    dest: Path | None = field(default=None, metadata={"unless": ["target_directory"]})
    """The name to rename one source to, or the directory to move the sources into. Absent when `-t` is given."""

    @staticmethod
    def access() -> dict[MvField, Access]:
        return {
            MvField.TARGET_DIRECTORY: Access.WRITE,
            MvField.SOURCES: Access.WRITE,
            MvField.DEST: Access.WRITE,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "mv", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        if self.target_directory is not None:
            sandbox.check(self.target_directory, Access.WRITE)
        for path in self.sources:
            sandbox.check_tree(path, Access.WRITE)
        if self.dest is not None:
            sandbox.check(self.dest, Access.WRITE)

    def start(
        self: Self,
        sandbox: Sandbox,
        executable: Path,
        environment: dict[str, str],
        stdin: int,
        stdout: int,
        stderr: int,
    ) -> subprocess.Popen[bytes]:
        """Start this command in the root of the sandbox, without checking it."""
        return subprocess.Popen(
            ["mv", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
