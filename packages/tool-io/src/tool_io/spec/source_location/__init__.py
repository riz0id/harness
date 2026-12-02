# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from typing import Self

from sandbox.spec import Access

from ..errors import InvalidInput


class SourceSpanField(StrEnum):
    START = "start"
    """Position of the first character in the span."""
    END = "end"
    """Position one past the last character in the span."""


@dataclass(kw_only=True)
class SourceSpan:
    """A range of text in a text file, from the position of its first character up to the position one past its last character."""

    start: SourceLocation
    """Position of the first character in the span."""
    end: SourceLocation
    """Position one past the last character in the span."""

    @staticmethod
    def access() -> dict[SourceSpanField, Access]:
        return {}

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("start", "end"):
                raise InvalidInput(field=key, expected="absent")
        if "start" not in data:
            raise InvalidInput(field="start", expected="present")
        start_value: object = data["start"]
        if not isinstance(start_value, dict):
            raise InvalidInput(field="start", expected="an object")
        try:
            start_parsed: SourceLocation = SourceLocation.parse(start_value)
        except InvalidInput as error:
            raise InvalidInput(
                field=f"start.{error.field}", expected=error.expected
            ) from None
        if "end" not in data:
            raise InvalidInput(field="end", expected="present")
        end_value: object = data["end"]
        if not isinstance(end_value, dict):
            raise InvalidInput(field="end", expected="an object")
        try:
            end_parsed: SourceLocation = SourceLocation.parse(end_value)
        except InvalidInput as error:
            raise InvalidInput(
                field=f"end.{error.field}", expected=error.expected
            ) from None
        return cls(start=start_parsed, end=end_parsed)


class SourceLocationField(StrEnum):
    LINE = "line"
    """Line number of the line the position is in, counting from 1."""
    COLUMN = "column"
    """Position in the line, counting characters from 0."""
    OFFSET = "offset"
    """Position in the file, counting characters from 0, including line endings."""


@dataclass(kw_only=True)
class SourceLocation:
    """A position in a text file."""

    line: int
    """Line number of the line the position is in, counting from 1."""
    column: int
    """Position in the line, counting characters from 0."""
    offset: int
    """Position in the file, counting characters from 0, including line endings."""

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
        for key in data:
            if key not in ("line", "column", "offset"):
                raise InvalidInput(field=key, expected="absent")
        if "line" not in data:
            raise InvalidInput(field="line", expected="present")
        line_value: object = data["line"]
        if isinstance(line_value, bool) or not isinstance(line_value, int):
            raise InvalidInput(field="line", expected="an integer")
        if line_value < 1:
            raise InvalidInput(field="line", expected="at least 1")
        if "column" not in data:
            raise InvalidInput(field="column", expected="present")
        column_value: object = data["column"]
        if isinstance(column_value, bool) or not isinstance(column_value, int):
            raise InvalidInput(field="column", expected="an integer")
        if column_value < 0:
            raise InvalidInput(field="column", expected="at least 0")
        if "offset" not in data:
            raise InvalidInput(field="offset", expected="present")
        offset_value: object = data["offset"]
        if isinstance(offset_value, bool) or not isinstance(offset_value, int):
            raise InvalidInput(field="offset", expected="an integer")
        if offset_value < 0:
            raise InvalidInput(field="offset", expected="at least 0")
        return cls(line=line_value, column=column_value, offset=offset_value)
