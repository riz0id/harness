# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast, override

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_str


class WriteInputField(StrEnum):
    PATH = "path"
    """Path of the file to write. A relative path is resolved against the workspace root."""
    CONTENT = "content"
    """The full text to write to the file."""


def build_write_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(
        Path, lambda value, kind: Path(structure_str(value, str))
    )
    return built


@dataclass(kw_only=True)
class WriteInput:
    """Arguments for one call of the write tool."""

    path: Path
    """Path of the file to write. A relative path is resolved against the workspace root."""
    content: str
    """The full text to write to the file."""
    CONVERTER: ClassVar[Converter] = build_write_input_converter()

    @staticmethod
    def access() -> dict[WriteInputField, Access]:
        return {
            WriteInputField.PATH: Access.WRITE,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class WriteResultField(StrEnum):
    PATH = "path"
    """The path that was written, resolved against the workspace root."""


def build_write_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class WriteResult:
    """The outcome of a successful write."""

    path: Path
    """The path that was written, resolved against the workspace root."""
    CONVERTER: ClassVar[Converter] = build_write_result_converter()

    @staticmethod
    def access() -> dict[WriteResultField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


def build_write_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class WriteError(Exception):
    """The base error class for `write` errors."""

    CONVERTER: ClassVar[Converter] = build_write_error_converter()

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class PathTakenErrorField(StrEnum):
    PATH = "path"
    """Path of the entry, resolved against the workspace root."""


def build_path_taken_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class PathTakenError(WriteError):
    """The path is already taken by an entry that is not a regular file, so a file cannot be written there."""

    path: Path
    """Path of the entry, resolved against the workspace root."""
    CONVERTER: ClassVar[Converter] = build_path_taken_error_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is taken by an entry that is not a regular file"

    @staticmethod
    def access() -> dict[PathTakenErrorField, Access]:
        return {}


class NotADirectoryField(StrEnum):
    PATH = "path"
    """Path of the entry that is not a directory, resolved against the workspace root."""


def build_not_adirectory_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class NotADirectory(WriteError):
    """A parent of the path is taken by an entry that is not a directory, so a file cannot be written there."""

    path: Path
    """Path of the entry that is not a directory, resolved against the workspace root."""
    CONVERTER: ClassVar[Converter] = build_not_adirectory_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not a directory"

    @staticmethod
    def access() -> dict[NotADirectoryField, Access]:
        return {}
