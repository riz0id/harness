# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from typing import ClassVar, Self, cast

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ...errors import InvalidInput
from ...runtime.cattrs import describe, structure_int


class SourceSpanField(StrEnum):
    START = "start"
    """Position of the first character in the span."""
    END = "end"
    """Position one past the last character in the span."""


def build_source_span_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(int, structure_int)
    return built


@dataclass(kw_only=True)
class SourceSpan:
    """A range of text in a text file, from the position of its first character up to the position one past its last character."""

    start: SourceLocation
    """Position of the first character in the span."""
    end: SourceLocation
    """Position one past the last character in the span."""
    CONVERTER: ClassVar[Converter] = build_source_span_converter()

    @staticmethod
    def access() -> dict[SourceSpanField, Access]:
        return {}

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class SourceLocationField(StrEnum):
    LINE = "line"
    """Line number of the line the position is in, counting from 1."""
    COLUMN = "column"
    """Position in the line, counting characters from 0."""
    OFFSET = "offset"
    """Position in the file, counting characters from 0, including line endings."""


def build_source_location_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(int, structure_int)
    return built


@dataclass(kw_only=True)
class SourceLocation:
    """A position in a text file."""

    line: int
    """Line number of the line the position is in, counting from 1."""
    column: int
    """Position in the line, counting characters from 0."""
    offset: int
    """Position in the file, counting characters from 0, including line endings."""
    CONVERTER: ClassVar[Converter] = build_source_location_converter()

    def __post_init__(self: Self) -> None:
        if self.line < 1:
            raise ValueError("line must be at least 1")
        if self.column < 0:
            raise ValueError("column must be at least 0")
        if self.offset < 0:
            raise ValueError("offset must be at least 0")

    @staticmethod
    def access() -> dict[SourceLocationField, Access]:
        return {}

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))
