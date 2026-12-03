# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class ChmodField(StrEnum):
    CHANGES = "changes"
    """Like verbose, but report only when a change is made."""
    SILENT = "silent"
    """Suppress most error messages."""
    VERBOSE = "verbose"
    """Output a diagnostic for every file processed."""
    DEREFERENCE = "dereference"
    """Affect the referent of each symbolic link, or each symbolic link itself when turned off."""
    PRESERVE_ROOT = "preserve_root"
    """Fail to operate recursively on `/`, or do not treat `/` specially when turned off."""
    REFERENCE = "reference"
    """Use the mode of this file instead of a mode word."""
    RECURSIVE = "recursive"
    """Change files and directories recursively."""
    FOLLOW_COMMAND_LINE_SYMLINKS = "follow_command_line_symlinks"
    """If a command line argument is a symbolic link to a directory, traverse it."""
    FOLLOW_SYMLINKS = "follow_symlinks"
    """Traverse every symbolic link to a directory encountered, or do not traverse any symbolic links when turned off."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    MODE = "mode"
    """The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given."""
    FILES = "files"
    """The files to change the mode of."""


@dataclass(kw_only=True)
class Chmod:
    """Change the mode of files, as GNU coreutils `chmod` does."""

    changes: bool = field(
        default=False, metadata={"long_names": ["--changes"], "short_names": ["-c"]}
    )
    """Like verbose, but report only when a change is made."""
    silent: bool = field(
        default=False,
        metadata={"long_names": ["--silent", "--quiet"], "short_names": ["-f"]},
    )
    """Suppress most error messages."""
    verbose: bool = field(
        default=False, metadata={"long_names": ["--verbose"], "short_names": ["-v"]}
    )
    """Output a diagnostic for every file processed."""
    dereference: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--dereference"],
            "off_names": ["-h", "--no-dereference"],
        },
    )
    """Affect the referent of each symbolic link, or each symbolic link itself when turned off."""
    preserve_root: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--preserve-root"],
            "off_names": ["--no-preserve-root"],
        },
    )
    """Fail to operate recursively on `/`, or do not treat `/` specially when turned off."""
    reference: Path | None = field(
        default=None, metadata={"long_names": ["--reference"]}
    )
    """Use the mode of this file instead of a mode word."""
    recursive: bool = field(
        default=False, metadata={"long_names": ["--recursive"], "short_names": ["-R"]}
    )
    """Change files and directories recursively."""
    follow_command_line_symlinks: bool = field(
        default=False, metadata={"short_names": ["-H"]}
    )
    """If a command line argument is a symbolic link to a directory, traverse it."""
    follow_symlinks: bool | None = field(
        default=None, metadata={"short_names": ["-L"], "off_names": ["-P"]}
    )
    """Traverse every symbolic link to a directory encountered, or do not traverse any symbolic links when turned off."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    mode: str | None = field(default=None, metadata={"unless": ["reference"]})
    """The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given."""
    files: list[Path] = field(metadata={"min_items": 1})
    """The files to change the mode of."""

    @staticmethod
    def access() -> dict[ChmodField, Access]:
        return {
            ChmodField.REFERENCE: Access.READ,
            ChmodField.FILES: Access.WRITE,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "chmod", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        if self.reference is not None:
            sandbox.check(self.reference, Access.READ)
        for path in self.files:
            sandbox.check(path, Access.WRITE)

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
            ["chmod", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
