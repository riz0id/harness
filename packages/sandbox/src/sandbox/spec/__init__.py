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
