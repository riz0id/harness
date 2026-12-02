# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self, override

from sandbox.spec import Access

from ..errors import InvalidInput


class WriteInputField(StrEnum):
    PATH = "path"
    """Path of the file to write. A relative path is resolved against the workspace root."""
    CONTENT = "content"
    """The full text to write to the file."""


@dataclass(kw_only=True)
class WriteInput:
    """Arguments for one call of the write tool."""

    path: Path
    """Path of the file to write. A relative path is resolved against the workspace root."""
    content: str
    """The full text to write to the file."""

    @staticmethod
    def access() -> dict[WriteInputField, Access]:
        return {
            WriteInputField.PATH: Access.WRITE,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("path", "content"):
                raise InvalidInput(field=key, expected="absent")
        if "path" not in data:
            raise InvalidInput(field="path", expected="present")
        path_value: object = data["path"]
        if not isinstance(path_value, str):
            raise InvalidInput(field="path", expected="a string")
        if "content" not in data:
            raise InvalidInput(field="content", expected="present")
        content_value: object = data["content"]
        if not isinstance(content_value, str):
            raise InvalidInput(field="content", expected="a string")
        return cls(path=Path(path_value), content=content_value)


class WriteResultField(StrEnum):
    PATH = "path"
    """The path that was written, resolved against the workspace root."""


@dataclass(kw_only=True)
class WriteResult:
    """The outcome of a successful write."""

    path: Path
    """The path that was written, resolved against the workspace root."""

    @staticmethod
    def access() -> dict[WriteResultField, Access]:
        return {}


@dataclass(kw_only=True)
class WriteError(Exception):
    """The base error class for `write` errors."""


class PathTakenErrorField(StrEnum):
    PATH = "path"
    """Path of the entry, resolved against the workspace root."""


@dataclass(kw_only=True)
class PathTakenError(WriteError):
    """The path is already taken by an entry that is not a regular file, so a file cannot be written there."""

    path: Path
    """Path of the entry, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is taken by an entry that is not a regular file"

    @staticmethod
    def access() -> dict[PathTakenErrorField, Access]:
        return {}


class NotADirectoryField(StrEnum):
    PATH = "path"
    """Path of the entry that is not a directory, resolved against the workspace root."""


@dataclass(kw_only=True)
class NotADirectory(WriteError):
    """A parent of the path is taken by an entry that is not a directory, so a file cannot be written there."""

    path: Path
    """Path of the entry that is not a directory, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not a directory"

    @staticmethod
    def access() -> dict[NotADirectoryField, Access]:
        return {}
