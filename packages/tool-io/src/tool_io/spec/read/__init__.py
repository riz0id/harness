from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from functools import wraps
from pathlib import Path
from sandbox import Access, Sandbox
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
class ReadFileError(ReadError):
    """The base class for `read` errors that concern a particular file."""
    path: Path
    """Path of the file the error concerns, resolved against the workspace root."""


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
    """A line read from the file is not valid UTF-8 text."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not valid UTF-8 text"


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


class Read(ABC):
    """Reads ranges of lines from text files in the workspace."""

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "read" in cls.__dict__ and not getattr(cls.__dict__["read"], "__isabstractmethod__", False):
            setattr(cls, "read", check_read(cls.__dict__["read"]))

    @abstractmethod
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """Read a range of lines from a text file in the workspace."""


def check_read(read: Callable[[Read, ReadInput], ReadResult]) -> Callable[[Read, ReadInput], ReadResult]:
    @wraps(read)
    def checked(self: Read, arguments: ReadInput) -> ReadResult:
        self.sandbox.check(arguments.path, Access.READ)
        return read(self, arguments)

    return checked
