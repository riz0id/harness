# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class StatCached(StrEnum):
    ALWAYS = "always"
    NEVER = "never"
    DEFAULT = "default"


class StatField(StrEnum):
    DEREFERENCE = "dereference"
    """Follow links."""
    FILE_SYSTEM = "file_system"
    """Display file system status instead of file status."""
    CACHED = "cached"
    """Specify how to use cached attributes."""
    FORMAT = "format"
    """Use this format instead of the default, with a newline after each use."""
    PRINTF = "printf"
    """Like `--format`, but interpret backslash escapes and do not output a trailing newline."""
    TERSE = "terse"
    """Print the information in terse form."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    FILES = "files"
    """The files to display the status of."""


@dataclass(kw_only=True)
class Stat:
    """Display file or file system status, as GNU coreutils `stat` does."""

    dereference: bool = field(
        default=False, metadata={"long_names": ["--dereference"], "short_names": ["-L"]}
    )
    """Follow links."""
    file_system: bool = field(
        default=False, metadata={"long_names": ["--file-system"], "short_names": ["-f"]}
    )
    """Display file system status instead of file status."""
    cached: StatCached | None = field(
        default=None, metadata={"long_names": ["--cached"]}
    )
    """Specify how to use cached attributes."""
    format: str | None = field(
        default=None, metadata={"long_names": ["--format"], "short_names": ["-c"]}
    )
    """Use this format instead of the default, with a newline after each use."""
    printf: str | None = field(default=None, metadata={"long_names": ["--printf"]})
    """Like `--format`, but interpret backslash escapes and do not output a trailing newline."""
    terse: bool = field(
        default=False, metadata={"long_names": ["--terse"], "short_names": ["-t"]}
    )
    """Print the information in terse form."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    files: list[Path] = field(metadata={"min_items": 1})
    """The files to display the status of."""

    @staticmethod
    def access() -> dict[StatField, Access]:
        return {
            StatField.FILES: Access.READ,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "stat", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        for path in self.files:
            sandbox.check_tree(path, Access.READ)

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
            ["stat", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
