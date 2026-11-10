from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class WriteInput:
    """Arguments for one call of the write tool."""
    path: Path
    """Path of the file to write. A relative path is resolved against the workspace root."""
    content: str
    """The full text to write to the file."""


@dataclass(kw_only=True)
class WriteResult:
    """The outcome of a successful write."""
    path: Path
    """The path that was written, resolved against the workspace root."""


@dataclass(kw_only=True)
class WriteError(Exception):
    """The base error class for `write` errors."""


@dataclass(kw_only=True)
class PathTakenError(WriteError):
    """The path is already taken by an entry that is not a regular file, so a file cannot be written there."""
    path: Path
    """Path of the entry, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is taken by an entry that is not a regular file"
