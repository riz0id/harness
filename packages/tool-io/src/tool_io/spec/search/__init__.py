from dataclasses import dataclass
from pathlib import Path
from sandbox import Glob
from typing import Self, override


@dataclass(kw_only=True)
class SearchInput:
    """Arguments for one call of the search tool."""
    glob: Glob
    """Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names."""
    pattern: str
    """Regular expression matched against each line of each file searched."""
    case_sensitive: bool = False
    """Whether `pattern` matches letters only in the same case."""
    limit: int | None = None
    """Most matches to return. When absent, every match is returned, however many there are."""

    def __post_init__(self: Self) -> None:
        if self.limit is not None and self.limit < 1:
            raise ValueError("limit must be at least 1")


@dataclass(kw_only=True)
class SourceLocation:
    """A position in a text file."""
    line: int
    """Line number of the line the position is in, counting from 1."""
    column: int
    """Position in the line, counting characters from 0."""
    offset: int
    """Position in the file, counting characters from 0, including line endings."""

    def __post_init__(self: Self) -> None:
        if self.line < 1:
            raise ValueError("line must be at least 1")
        if self.column < 0:
            raise ValueError("column must be at least 0")
        if self.offset < 0:
            raise ValueError("offset must be at least 0")


@dataclass(kw_only=True)
class SearchMatch:
    """A match of `pattern` in a line of a file."""
    path: Path
    """Path of the file, resolved against the workspace root."""
    location: SourceLocation
    """Location of the first character of the match."""
    text: str
    """The text that `pattern` matched, in full, however long it is."""


@dataclass(kw_only=True)
class SearchResult:
    """The matches found by a search."""
    matches: list[SearchMatch]
    """The matches, ordered by path, then by line, then by position in the line."""
    truncated: bool
    """Whether more matches exist than were returned, because the search reached `limit`. Always false when no `limit` was given."""
    denied: list[Path]
    """Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them."""


@dataclass(kw_only=True)
class SearchError(Exception):
    """The base error class for `search` errors."""


@dataclass(kw_only=True)
class InvalidPatternError(SearchError):
    """`pattern` is not a valid regular expression."""
    pattern: str
    """The `pattern` the call was made with."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.pattern} is not a valid regular expression"
