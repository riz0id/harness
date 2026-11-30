# Generated from TypeSpec. Do not edit.

from ..source_location import SourceSpan
from dataclasses import dataclass
from pathlib import Path
from typing import Self, override


@dataclass(kw_only=True)
class UpdateInput:
    """Arguments for one call of the update tool."""
    path: Path
    """Path of the file to update. A relative path is resolved against the workspace root. The file is read and rewritten in full, however large it is."""
    old_string: str
    """The exact text to replace, matched character for character, including whitespace and indentation."""
    new_string: str
    """The text to put in place of `old_string`. Must differ from `old_string`."""
    span: SourceSpan | None = None
    """The range of the file to update over, as in the `span` of a read. Only occurrences of `old_string` that lie wholly inside it are replaced. The whole file is updated over when omitted."""

    def __post_init__(self: Self) -> None:
        if len(self.old_string) == 0:
            raise ValueError("old_string must not be empty")


@dataclass(kw_only=True)
class UpdateResult:
    """The outcome of a successful update."""
    path: Path
    """The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0."""
    replacements: int
    """Number of occurrences of `old_string` that were replaced."""


@dataclass(kw_only=True)
class UpdateError(Exception):
    """The base error class for `update` errors."""


@dataclass(kw_only=True)
class NoChange(UpdateError):
    """`old_string` and `new_string` are the same, so the update would change nothing."""
    text: str
    """The text that `old_string` and `new_string` were both given."""

    @override
    def __str__(self: Self) -> str:
        return f"old_string and new_string are both {self.text}"


@dataclass(kw_only=True)
class SpanOutOfRange(UpdateError):
    """`span` ends past the end of the file, so it does not lie within the file."""
    end: int
    """The offset that `span` ends at."""
    file_size: int
    """The size of the file in the same units the offset is reported in."""

    @override
    def __str__(self: Self) -> str:
        return f"span ends at offset {self.end}, past the end of the file, which has {self.file_size} characters"
