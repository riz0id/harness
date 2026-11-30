# Generated from TypeSpec. Do not edit.

from ..source_location import SourceSpan
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from sandbox.spec import Access
from typing import Self, override


class ReadInputField(StrEnum):
    PATH = "path"
    """Path of the file to read. A relative path is resolved against the workspace root."""
    OFFSET = "offset"
    """Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters."""
    LIMIT = "limit"
    """Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it."""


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

    @staticmethod
    def access() -> dict[ReadInputField, Access]:
        return {
            ReadInputField.PATH: Access.READ,
        }


class ReadResultField(StrEnum):
    PATH = "path"
    """The path that was read, resolved against the workspace root."""
    CONTENT = "content"
    """The text read, covered by `span`."""
    SPAN = "span"
    """Range of `content` in the file. The span ends one past the last character in `content`, which is where a read continues from. Its end equals its start when `content` is empty."""
    TRUNCATED = "truncated"
    """Whether `content` stopped short of the requested range because it reached the size limit."""


@dataclass(kw_only=True)
class ReadResult:
    """A range of text read from a text file."""
    path: Path
    """The path that was read, resolved against the workspace root."""
    content: str
    """The text read, covered by `span`."""
    span: SourceSpan
    """Range of `content` in the file. The span ends one past the last character in `content`, which is where a read continues from. Its end equals its start when `content` is empty."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit."""

    @staticmethod
    def access() -> dict[ReadResultField, Access]:
        return {}


@dataclass(kw_only=True)
class ReadError(Exception):
    """The base error class for `read` errors."""


class OffsetOutOfRangeField(StrEnum):
    OFFSET = "offset"
    """The `offset` the call was made with."""
    FILE_SIZE = "file_size"
    """The size of the file in the same units the offset is reported in."""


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

    @staticmethod
    def access() -> dict[OffsetOutOfRangeField, Access]:
        return {}
