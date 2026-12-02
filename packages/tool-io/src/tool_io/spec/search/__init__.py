# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self, override

from sandbox import Glob
from sandbox.spec import Access

from ..errors import InvalidInput
from ..source_location import SourceLocation


class SearchInputField(StrEnum):
    GLOB = "glob"
    """Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names."""
    PATTERN = "pattern"
    """Regular expression matched against each line of each file searched."""
    CASE_SENSITIVE = "case_sensitive"
    """Whether `pattern` matches letters only in the same case."""
    LIMIT = "limit"
    """Most matches to return. The default value 0 means no limit."""


@dataclass(kw_only=True)
class SearchInput:
    """Arguments for one call of the search tool."""

    glob: Glob
    """Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names."""
    pattern: str
    """Regular expression matched against each line of each file searched."""
    case_sensitive: bool = False
    """Whether `pattern` matches letters only in the same case."""
    limit: int = 0
    """Most matches to return. The default value 0 means no limit."""

    def __post_init__(self: Self) -> None:
        if self.limit < 0:
            raise ValueError("limit must be at least 0")

    @staticmethod
    def access() -> dict[SearchInputField, Access]:
        return {
            SearchInputField.GLOB: Access.READ,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("glob", "pattern", "case_sensitive", "limit"):
                raise InvalidInput(field=key, expected="absent")
        if "glob" not in data:
            raise InvalidInput(field="glob", expected="present")
        glob_value: object = data["glob"]
        if not isinstance(glob_value, str):
            raise InvalidInput(field="glob", expected="a string")
        if "pattern" not in data:
            raise InvalidInput(field="pattern", expected="present")
        pattern_value: object = data["pattern"]
        if not isinstance(pattern_value, str):
            raise InvalidInput(field="pattern", expected="a string")
        case_sensitive_value: object = data.get("case_sensitive", False)
        if not isinstance(case_sensitive_value, bool):
            raise InvalidInput(field="case_sensitive", expected="a boolean")
        limit_value: object = data.get("limit", 0)
        if isinstance(limit_value, bool) or not isinstance(limit_value, int):
            raise InvalidInput(field="limit", expected="an integer")
        if limit_value < 0:
            raise InvalidInput(field="limit", expected="at least 0")
        return cls(
            glob=Glob(glob_value),
            pattern=pattern_value,
            case_sensitive=case_sensitive_value,
            limit=limit_value,
        )


class SearchMatchField(StrEnum):
    PATH = "path"
    """Path of the file, resolved against the workspace root."""
    LOCATION = "location"
    """Location of the first character of the match."""
    TEXT = "text"
    """The text that `pattern` matched, in full, however long it is."""


@dataclass(kw_only=True)
class SearchMatch:
    """A match of `pattern` in a line of a file."""

    path: Path
    """Path of the file, resolved against the workspace root."""
    location: SourceLocation
    """Location of the first character of the match."""
    text: str
    """The text that `pattern` matched, in full, however long it is."""

    @staticmethod
    def access() -> dict[SearchMatchField, Access]:
        return {}


class SearchResultField(StrEnum):
    MATCHES = "matches"
    """The matches, ordered by path, then by line, then by position in the line."""
    TRUNCATED = "truncated"
    """Whether more matches exist than were returned, because the search reached `limit`. Always false when `limit` is 0."""
    DENIED = "denied"
    """Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them."""


@dataclass(kw_only=True)
class SearchResult:
    """The matches found by a search."""

    matches: list[SearchMatch]
    """The matches, ordered by path, then by line, then by position in the line."""
    truncated: bool
    """Whether more matches exist than were returned, because the search reached `limit`. Always false when `limit` is 0."""
    denied: list[Path]
    """Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them."""

    @staticmethod
    def access() -> dict[SearchResultField, Access]:
        return {}


@dataclass(kw_only=True)
class SearchError(Exception):
    """The base error class for `search` errors."""


class InvalidPatternErrorField(StrEnum):
    PATTERN = "pattern"
    """The `pattern` the call was made with."""


@dataclass(kw_only=True)
class InvalidPatternError(SearchError):
    """`pattern` is not a valid regular expression."""

    pattern: str
    """The `pattern` the call was made with."""

    @override
    def __str__(self: Self) -> str:
        return f"{self.pattern} is not a valid regular expression"

    @staticmethod
    def access() -> dict[InvalidPatternErrorField, Access]:
        return {}
