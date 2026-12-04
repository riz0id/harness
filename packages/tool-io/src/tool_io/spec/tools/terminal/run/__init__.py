# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from typing import ClassVar, Self, cast, override

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_int, structure_str


class RunInputField(StrEnum):
    SOURCE = "source"
    """The shell source to run."""
    TIMEOUT = "timeout"
    """Most seconds the whole source may run for before it is stopped. 120 when omitted."""


def build_run_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    return built


@dataclass(kw_only=True)
class RunInput:
    """Arguments for one call of the run tool."""

    source: str
    """The shell source to run."""
    timeout: int = 120
    """Most seconds the whole source may run for before it is stopped. 120 when omitted."""
    CONVERTER: ClassVar[Converter] = build_run_input_converter()

    def __post_init__(self: Self) -> None:
        if self.timeout < 1:
            raise ValueError("timeout must be at least 1")

    @staticmethod
    def access() -> dict[RunInputField, Access]:
        return {}

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class RunResultField(StrEnum):
    EXIT_CODE = "exit_code"
    """Exit status of the last pipeline run. A negative value -N means the program was ended by signal N."""
    STDOUT = "stdout"
    """The text the source wrote to standard output, up to the first 262144 characters of it."""
    STDOUT_TRUNCATED = "stdout_truncated"
    """Whether the text the source wrote to standard output was cut short to fit in `stdout`."""
    STDERR = "stderr"
    """The text the source wrote to standard error, up to the first 262144 characters of it."""
    STDERR_TRUNCATED = "stderr_truncated"
    """Whether the text the source wrote to standard error was cut short to fit in `stderr`."""


def build_run_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class RunResult:
    """The outcome of shell source that ran to completion."""

    exit_code: int
    """Exit status of the last pipeline run. A negative value -N means the program was ended by signal N."""
    stdout: str
    """The text the source wrote to standard output, up to the first 262144 characters of it."""
    stdout_truncated: bool
    """Whether the text the source wrote to standard output was cut short to fit in `stdout`."""
    stderr: str
    """The text the source wrote to standard error, up to the first 262144 characters of it."""
    stderr_truncated: bool
    """Whether the text the source wrote to standard error was cut short to fit in `stderr`."""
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


class TimedOutField(StrEnum):
    TIMEOUT = "timeout"
    """The timeout that elapsed, in seconds."""
    STDOUT = "stdout"
    """The text the source wrote to standard output before it was stopped, up to the first 262144 characters of it."""
    STDOUT_TRUNCATED = "stdout_truncated"
    """Whether the text the source wrote to standard output was cut short to fit in `stdout`."""
    STDERR = "stderr"
    """The text the source wrote to standard error before it was stopped, up to the first 262144 characters of it."""
    STDERR_TRUNCATED = "stderr_truncated"
    """Whether the text the source wrote to standard error was cut short to fit in `stderr`."""


def build_timed_out_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class TimedOut(RunError):
    """The source did not finish within the timeout, and was stopped."""

    timeout: int
    """The timeout that elapsed, in seconds."""
    stdout: str
    """The text the source wrote to standard output before it was stopped, up to the first 262144 characters of it."""
    stdout_truncated: bool
    """Whether the text the source wrote to standard output was cut short to fit in `stdout`."""
    stderr: str
    """The text the source wrote to standard error before it was stopped, up to the first 262144 characters of it."""
    stderr_truncated: bool
    """Whether the text the source wrote to standard error was cut short to fit in `stderr`."""
    CONVERTER: ClassVar[Converter] = build_timed_out_converter()

    @override
    def __str__(self: Self) -> str:
        return f"the source did not finish within {self.timeout} seconds"

    @staticmethod
    def access() -> dict[TimedOutField, Access]:
        return {}


class ShellErrorField(StrEnum):
    MESSAGE = "message"
    """A description of what is wrong."""


def build_shell_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class ShellError(RunError):
    """The source is not valid in the supported shell language, or could not be run."""

    message: str
    """A description of what is wrong."""
    CONVERTER: ClassVar[Converter] = build_shell_error_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.message}"

    @staticmethod
    def access() -> dict[ShellErrorField, Access]:
        return {}
