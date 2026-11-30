# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from sandbox.spec import Access
from typing import Self, override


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
