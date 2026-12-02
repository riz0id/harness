# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast, override

from cattrs import Converter
from sandbox.spec import Access


class NotTextField(StrEnum):
    PATH = "path"
    """Path of the file that is not valid UTF-8 text, resolved against the workspace root."""


def build_not_text_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class NotText(Exception):
    """The file is not valid UTF-8 text."""

    path: Path
    """Path of the file that is not valid UTF-8 text, resolved against the workspace root."""
    CONVERTER: ClassVar[Converter] = build_not_text_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not valid UTF-8 text"

    @staticmethod
    def access() -> dict[NotTextField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class OutOfRangeErrorField(StrEnum):
    OFFSET = "offset"
    """The offset that is past the end of the file. For `update`, it is the offset that `span` ends at."""
    FILE_SIZE = "file_size"
    """The size of the file in the same units the offset is reported in."""


def build_out_of_range_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class OutOfRangeError(Exception):
    """A position in the file is past the end of the file, so it does not lie within the file."""

    offset: int
    """The offset that is past the end of the file. For `update`, it is the offset that `span` ends at."""
    file_size: int
    """The size of the file in the same units the offset is reported in."""
    CONVERTER: ClassVar[Converter] = build_out_of_range_error_converter()

    @override
    def __str__(self: Self) -> str:
        return f"offset {self.offset} is past the end of the file, which has {self.file_size} characters"

    @staticmethod
    def access() -> dict[OutOfRangeErrorField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class InvalidInputField(StrEnum):
    ERRORS = "errors"
    """Each problem found in the input, written as a message followed by the path of the value it is about."""


def build_invalid_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class InvalidInput(Exception):
    """The input of a tool call does not match the input the tool declares."""

    errors: list[str]
    """Each problem found in the input, written as a message followed by the path of the value it is about."""
    CONVERTER: ClassVar[Converter] = build_invalid_input_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{', '.join(str(item) for item in self.errors)}"

    @staticmethod
    def access() -> dict[InvalidInputField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))
