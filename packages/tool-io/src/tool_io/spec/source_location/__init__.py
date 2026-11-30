# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from typing import Self


@dataclass(kw_only=True)
class SourceSpan:
    """A range of text in a text file, from the position of its first character up to the position one past its last character."""
    start: SourceLocation
    """Position of the first character in the span."""
    end: SourceLocation
    """Position one past the last character in the span."""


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
