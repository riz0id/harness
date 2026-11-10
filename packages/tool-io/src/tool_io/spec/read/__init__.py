from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class ReadInput:
    """Arguments for one call of the read tool."""

    path: Path
    """Path of the file to read. A relative path is resolved against the workspace root."""
    offset: int = 0
    """Line number to start reading from, counting from 0."""
    limit: int | None = None
    """Most lines to return, starting at `offset`. When absent, lines are returned up to the end of the file or the size limit, whichever comes first."""

    def __post_init__(self: Self) -> None:
        if self.offset < 0:
            raise ValueError("offset must be at least 0")
        if self.limit is not None and self.limit < 0:
            raise ValueError("limit must be at least 0")


@dataclass(kw_only=True)
class ReadResult:
    """A range of lines read from a text file."""

    path: Path
    """The path that was read, resolved against the workspace root."""
    content: str
    """The lines read, joined with newlines. Lines longer than the line limit are cut short."""
    start_line: int
    """Line number of the first line in `content`, counting from 0. Equal to `offset`."""
    end_line: int
    """Line number one past the last line in `content`, counting from 0. Pass it as `offset` to continue reading. Equal to `start_line` when `content` is empty."""
    total_lines: int
    """Number of lines read, which are the lines in `content`."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit, or because a line was cut."""


@dataclass(kw_only=True)
class ReadError(Exception):
    """The base error class for `read` errors."""


@dataclass(kw_only=True)
class OffsetOutOfRange(ReadError):
    """`offset` is greater than `total_lines`."""

    offset: int
    """The `offset` the call was made with."""
    total_lines: int
    """Number of lines in the whole file."""

    @override
    def __str__(self: Self) -> str:
        return f"offset {self.offset} is past the end of the file, which has {self.total_lines} lines"
