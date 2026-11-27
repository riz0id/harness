# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class RunInput:
    """Arguments for one call of the run tool."""
    program: Path
    """Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path."""
    args: list[str]
    """The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion."""


@dataclass(kw_only=True)
class RunResult:
    """The outcome of a program that ran to completion."""
    program: Path
    """The path that was run, resolved against the workspace root."""
    exit_code: int
    """Exit status of the program. A negative value -N means the program was ended by signal N."""
    stdout: str
    """The text the program wrote to standard output, in full, however long it is."""
    stderr: str
    """The text the program wrote to standard error, in full, however long it is."""


@dataclass(kw_only=True)
class RunError(Exception):
    """The base error class for `run` errors."""


@dataclass(kw_only=True)
class NotExecutable(RunError):
    """The file is not in a format the operating system can execute."""
    path: Path
    """Path of the file, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not an executable program"
