# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self, override

from sandbox.spec import Access


class NotTextField(StrEnum):
    PATH = "path"
    """Path of the file that is not valid UTF-8 text, resolved against the workspace root."""


@dataclass(kw_only=True)
class NotText(Exception):
    """The file is not valid UTF-8 text."""

    path: Path
    """Path of the file that is not valid UTF-8 text, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not valid UTF-8 text"

    @staticmethod
    def access() -> dict[NotTextField, Access]:
        return {}


class OutOfRangeErrorField(StrEnum):
    OFFSET = "offset"
    """The offset that is past the end of the file. For `update`, it is the offset that `span` ends at."""
    FILE_SIZE = "file_size"
    """The size of the file in the same units the offset is reported in."""


@dataclass(kw_only=True)
class OutOfRangeError(Exception):
    """A position in the file is past the end of the file, so it does not lie within the file."""

    offset: int
    """The offset that is past the end of the file. For `update`, it is the offset that `span` ends at."""
    file_size: int
    """The size of the file in the same units the offset is reported in."""

    @override
    def __str__(self: Self) -> str:
        return f"offset {self.offset} is past the end of the file, which has {self.file_size} characters"

    @staticmethod
    def access() -> dict[OutOfRangeErrorField, Access]:
        return {}
