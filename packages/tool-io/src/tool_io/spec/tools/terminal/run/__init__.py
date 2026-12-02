# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast, get_origin, override

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_int, structure_list, structure_str


class RunInputField(StrEnum):
    PROGRAM = "program"
    """Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path."""
    ARGS = "args"
    """The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion."""
    TIMEOUT = "timeout"
    """Most seconds the program may run for before it is killed. 120 when omitted."""


def build_run_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    built.register_structure_hook(
        Path, lambda value, kind: Path(structure_str(value, str))
    )
    built.register_structure_hook_factory(
        lambda kind: get_origin(kind) is list, structure_list
    )
    return built


@dataclass(kw_only=True)
class RunInput:
    """Arguments for one call of the run tool."""

    program: Path
    """Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path."""
    args: list[str]
    """The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion."""
    timeout: int = 120
    """Most seconds the program may run for before it is killed. 120 when omitted."""
    CONVERTER: ClassVar[Converter] = build_run_input_converter()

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
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class RunResultField(StrEnum):
    PROGRAM = "program"
    """The path that was run, resolved against the workspace root."""
    EXIT_CODE = "exit_code"
    """Exit status of the program. A negative value -N means the program was ended by signal N."""
    STDOUT = "stdout"
    """The text the program wrote to standard output, in full, however long it is."""
    STDERR = "stderr"
    """The text the program wrote to standard error, in full, however long it is."""


def build_run_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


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
    CONVERTER: ClassVar[Converter] = build_run_result_converter()

    @staticmethod
    def access() -> dict[RunResultField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


def build_run_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class RunError(Exception):
    """The base error class for `run` errors."""

    CONVERTER: ClassVar[Converter] = build_run_error_converter()

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class NotExecutableField(StrEnum):
    PATH = "path"
    """Path of the file, resolved against the workspace root."""


def build_not_executable_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class NotExecutable(RunError):
    """The file is not in a format the operating system can execute."""

    path: Path
    """Path of the file, resolved against the workspace root."""
    CONVERTER: ClassVar[Converter] = build_not_executable_converter()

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


def build_timed_out_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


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
    CONVERTER: ClassVar[Converter] = build_timed_out_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} did not finish within {self.timeout} seconds"

    @staticmethod
    def access() -> dict[TimedOutField, Access]:
        return {}
