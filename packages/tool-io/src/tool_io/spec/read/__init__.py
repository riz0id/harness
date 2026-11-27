# Generated from TypeSpec. Do not edit.

from ..source_location import SourceLocation
from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class ReadInput:
    """Arguments for one call of the read tool."""
    path: Path
    """Path of the file to read. A relative path is resolved against the workspace root."""
    offset: int = 0
    """Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters."""
    limit: int = 0
    """Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it."""

    def __post_init__(self: Self) -> None:
        if self.offset < 0:
            raise ValueError("offset must be at least 0")
        if self.limit < 0:
            raise ValueError("limit must be at least 0")


@dataclass(kw_only=True)
class ReadResult:
    """A range of text read from a text file."""
    path: Path
    """The path that was read, resolved against the workspace root."""
    content: str
    """The text read, starting at `offset`."""
    start: SourceLocation
    """Position of the first character in `content`."""
    end: SourceLocation
    """Position one past the last character in `content`, which is where a read continues from. Equal to `start` when `content` is empty."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit."""


@dataclass(kw_only=True)
class ReadError(Exception):
    """The base error class for `read` errors."""


@dataclass(kw_only=True)
class OffsetOutOfRange(ReadError):
    """`offset` is greater than `file_size`."""
    offset: int
    """The `offset` the call was made with."""
    file_size: int
    """The size of the file in the same units the offset is reported in."""

    @override
    def __str__(self: Self) -> str:
        return f"offset {self.offset} is past the end of the file, which has {self.file_size} characters"
