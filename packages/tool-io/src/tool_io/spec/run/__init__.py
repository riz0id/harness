# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self, override

from sandbox.spec import Access

from ..errors import InvalidInput


class RunInputField(StrEnum):
    PROGRAM = "program"
    """Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path."""
    ARGS = "args"
    """The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion."""
    TIMEOUT = "timeout"
    """Most seconds the program may run for before it is killed. 120 when omitted."""


@dataclass(kw_only=True)
class RunInput:
    """Arguments for one call of the run tool."""

    program: Path
    """Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path."""
    args: list[str]
    """The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion."""
    timeout: int = 120
    """Most seconds the program may run for before it is killed. 120 when omitted."""

    def __post_init__(self: Self) -> None:
        if self.timeout < 1:
            raise ValueError("timeout must be at least 1")

    @staticmethod
    def access() -> dict[RunInputField, Access]:
        return {
            RunInputField.PROGRAM: Access.EXECUTE,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("program", "args", "timeout"):
                raise InvalidInput(field=key, expected="absent")
        if "program" not in data:
            raise InvalidInput(field="program", expected="present")
        program_value: object = data["program"]
        if not isinstance(program_value, str):
            raise InvalidInput(field="program", expected="a string")
        if "args" not in data:
            raise InvalidInput(field="args", expected="present")
        args_value: object = data["args"]
        if not isinstance(args_value, list) or any(
            not isinstance(item, str) for item in args_value
        ):
            raise InvalidInput(field="args", expected="a list of strings")
        timeout_value: object = data.get("timeout", 120)
        if isinstance(timeout_value, bool) or not isinstance(timeout_value, int):
            raise InvalidInput(field="timeout", expected="an integer")
        if timeout_value < 1:
            raise InvalidInput(field="timeout", expected="at least 1")
        return cls(program=Path(program_value), args=args_value, timeout=timeout_value)


class RunResultField(StrEnum):
    PROGRAM = "program"
    """The path that was run, resolved against the workspace root."""
    EXIT_CODE = "exit_code"
    """Exit status of the program. A negative value -N means the program was ended by signal N."""
    STDOUT = "stdout"
    """The text the program wrote to standard output, in full, however long it is."""
    STDERR = "stderr"
    """The text the program wrote to standard error, in full, however long it is."""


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

    @staticmethod
    def access() -> dict[RunResultField, Access]:
        return {}


@dataclass(kw_only=True)
class RunError(Exception):
    """The base error class for `run` errors."""


class NotExecutableField(StrEnum):
    PATH = "path"
    """Path of the file, resolved against the workspace root."""


@dataclass(kw_only=True)
class NotExecutable(RunError):
    """The file is not in a format the operating system can execute."""

    path: Path
    """Path of the file, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not an executable program"

    @staticmethod
    def access() -> dict[NotExecutableField, Access]:
        return {}


class TimedOutField(StrEnum):
    PATH = "path"
    """Path of the program, resolved against the workspace root."""
    TIMEOUT = "timeout"
    """The timeout that elapsed, in seconds."""
    STDOUT = "stdout"
    """The text the program wrote to standard output before it was killed."""
    STDERR = "stderr"
    """The text the program wrote to standard error before it was killed."""


@dataclass(kw_only=True)
class TimedOut(RunError):
    """The program did not finish within the timeout, and was killed."""

    path: Path
    """Path of the program, resolved against the workspace root."""
    timeout: int
    """The timeout that elapsed, in seconds."""
    stdout: str
    """The text the program wrote to standard output before it was killed."""
    stderr: str
    """The text the program wrote to standard error before it was killed."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} did not finish within {self.timeout} seconds"

    @staticmethod
    def access() -> dict[TimedOutField, Access]:
        return {}
