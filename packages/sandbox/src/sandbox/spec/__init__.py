from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class Denied(Exception):
    """The sandbox does not grant the access a call needs to some paths."""
    paths: list[Path]
    """The paths that access was denied to, as the caller gave them."""

    def __post_init__(self: Self) -> None:
        if len(self.paths) == 0:
            raise ValueError("paths must not be empty")

    @override
    def __str__(self: Self) -> str:
        return f"access to {', '.join(str(item) for item in self.paths)} is denied"


@dataclass(kw_only=True)
class FileNotFound(Exception):
    """No file exists at the path."""
    path: Path
    """Path the file was expected at, as the caller gave it."""

    @override
    def __str__(self: Self) -> str:
        return f"no file exists at {self.path}"


@dataclass(kw_only=True)
class NotAFile(Exception):
    """The path names a directory or another non-file entry."""
    path: Path
    """Path that is not a regular file, as the caller gave it."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.path} is not a regular file"
