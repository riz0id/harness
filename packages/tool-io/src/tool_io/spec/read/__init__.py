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


@dataclass(kw_only=True)
class ReadResult:
    """A range of lines read from a text file."""
    path: Path
    """The path that was read, resolved to an absolute path."""
    content: str
    """The lines read, joined with newlines. Lines longer than the line limit are cut short."""
    start_line: int
    """Line number of the first line in `content`, counting from 0. Equal to `offset`."""
    end_line: int
    """Line number one past the last line in `content`, counting from 0. Pass it as `offset` to continue reading. Equal to `start_line` when `content` is empty."""
    total_lines: int
    """Number of lines in the whole file."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit, or because a line was cut."""


@dataclass(kw_only=True)
class ReadError(Exception):
    """The base error class for `read` errors."""


@dataclass(kw_only=True)
class ReadFileError(ReadError):
    """The base class for `read` errors that concern a particular file."""
    path: Path


@dataclass(kw_only=True)
class FileNotFound(ReadFileError):
    """No file exists at the path."""

    @override
    def __str__(self: Self) -> str:
        return f"no file exists at {self.path}"


@dataclass(kw_only=True)
class NotAFile(ReadFileError):
    """The path names a directory or another non-file entry."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not a regular file"


@dataclass(kw_only=True)
class NotText(ReadFileError):
    """The file is not valid UTF-8 text."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not valid UTF-8 text"


@dataclass(kw_only=True)
class ReadDenied(ReadFileError):
    """The sandbox does not grant read access to the path, or the path escapes the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"read access to {self.path} is denied"


@dataclass(kw_only=True)
class OffsetOutOfRange(ReadError):
    """`offset` is greater than `total_lines`."""
    offset: int
    total_lines: int

    @override
    def __str__(self: Self) -> str:
        return f"offset {self.offset} is past the end of the file, which has {self.total_lines} lines"
