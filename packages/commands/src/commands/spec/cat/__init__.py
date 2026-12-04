# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class CatField(StrEnum):
    SHOW_ALL = "show_all"
    """Equivalent to `-vET`."""
    NUMBER_NONBLANK = "number_nonblank"
    """Number nonempty output lines. Overrides `-n`."""
    SHOW_NONPRINTING_ENDS = "show_nonprinting_ends"
    """Equivalent to `-vE`."""
    SHOW_ENDS = "show_ends"
    """Display `$` at the end of each line."""
    NUMBER = "number"
    """Number all output lines."""
    SQUEEZE_BLANK = "squeeze_blank"
    """Suppress repeated empty output lines."""
    SHOW_NONPRINTING_TABS = "show_nonprinting_tabs"
    """Equivalent to `-vT`."""
    SHOW_TABS = "show_tabs"
    """Display tab characters as `^I`."""
    UNBUFFERED = "unbuffered"
    """Ignored."""
    SHOW_NONPRINTING = "show_nonprinting"
    """Use `^` and `M-` notation, except for line feeds and tabs."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    FILES = "files"
    """The files to concatenate, in order. Standard input is read when there are none, and wherever a file is `-`."""


@dataclass(kw_only=True)
class Cat:
    """Concatenate files to standard output, as GNU coreutils `cat` does."""

    show_all: bool = field(
        default=False, metadata={"long_names": ["--show-all"], "short_names": ["-A"]}
    )
    """Equivalent to `-vET`."""
    number_nonblank: bool = field(
        default=False,
        metadata={"long_names": ["--number-nonblank"], "short_names": ["-b"]},
    )
    """Number nonempty output lines. Overrides `-n`."""
    show_nonprinting_ends: bool = field(default=False, metadata={"short_names": ["-e"]})
    """Equivalent to `-vE`."""
    show_ends: bool = field(
        default=False, metadata={"long_names": ["--show-ends"], "short_names": ["-E"]}
    )
    """Display `$` at the end of each line."""
    number: bool = field(
        default=False, metadata={"long_names": ["--number"], "short_names": ["-n"]}
    )
    """Number all output lines."""
    squeeze_blank: bool = field(
        default=False,
        metadata={"long_names": ["--squeeze-blank"], "short_names": ["-s"]},
    )
    """Suppress repeated empty output lines."""
    show_nonprinting_tabs: bool = field(default=False, metadata={"short_names": ["-t"]})
    """Equivalent to `-vT`."""
    show_tabs: bool = field(
        default=False, metadata={"long_names": ["--show-tabs"], "short_names": ["-T"]}
    )
    """Display tab characters as `^I`."""
    unbuffered: bool = field(default=False, metadata={"short_names": ["-u"]})
    """Ignored."""
    show_nonprinting: bool = field(
        default=False,
        metadata={"long_names": ["--show-nonprinting"], "short_names": ["-v"]},
    )
    """Use `^` and `M-` notation, except for line feeds and tabs."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    files: list[Path]
    """The files to concatenate, in order. Standard input is read when there are none, and wherever a file is `-`."""

    @staticmethod
    def access() -> dict[CatField, Access]:
        return {
            CatField.FILES: Access.READ,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "cat", arguments))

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
            ["cat", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
