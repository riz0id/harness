from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class Denied(Exception):
    """The sandbox does not grant the access a call needs to a path, or the path escapes the workspace root."""
    path: Path
    """The path that access was denied to."""

    @override
    def __str__(self: Self) -> str:
        return f"access to {self.path} is denied"


@dataclass(kw_only=True)
class FileNotFound(Exception):
    """No file exists at the path."""
    path: Path
    """Path the file was expected at, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"no file exists at {self.path}"


@dataclass(kw_only=True)
class NotAFile(Exception):
    """The path names a directory or another non-file entry."""
    path: Path
    """Path that is not a regular file, resolved against the workspace root."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not a regular file"
