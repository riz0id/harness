# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox.spec import Access

from ..errors import InvalidInput
from ..source_location import SourceSpan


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

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("path", "offset", "limit"):
                raise InvalidInput(field=key, expected="absent")
        if "path" not in data:
            raise InvalidInput(field="path", expected="present")
        path_value: object = data["path"]
        if not isinstance(path_value, str):
            raise InvalidInput(field="path", expected="a string")
        offset_value: object = data.get("offset", 0)
        if isinstance(offset_value, bool) or not isinstance(offset_value, int):
            raise InvalidInput(field="offset", expected="an integer")
        if offset_value < 0:
            raise InvalidInput(field="offset", expected="at least 0")
        limit_value: object = data.get("limit", 0)
        if isinstance(limit_value, bool) or not isinstance(limit_value, int):
            raise InvalidInput(field="limit", expected="an integer")
        if limit_value < 0:
            raise InvalidInput(field="limit", expected="at least 0")
        return cls(path=Path(path_value), offset=offset_value, limit=limit_value)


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
