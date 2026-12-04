# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast, override

from cattrs import BaseValidationError, Converter, transform_error
from sandbox import Glob
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_bool, structure_int, structure_str
from ...source_location import SourceLocation


class SearchInputField(StrEnum):
    GLOB = "glob"
    """Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names."""
    PATTERN = "pattern"
    """Regular expression matched against each line of each file searched."""
    CASE_SENSITIVE = "case_sensitive"
    """Whether `pattern` matches letters only in the same case."""
    LIMIT = "limit"
    """Most matches to return, up to a cap of 1000 matches. The default value 0 means the cap, and larger values are reduced to it."""


def build_search_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    built.register_structure_hook(bool, structure_bool)
    built.register_structure_hook(
        Glob, lambda value, kind: Glob(structure_str(value, str))
    )
    return built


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
    """Most matches to return, up to a cap of 1000 matches. The default value 0 means the cap, and larger values are reduced to it."""
    CONVERTER: ClassVar[Converter] = build_search_input_converter()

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
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class SearchMatchField(StrEnum):
    PATH = "path"
    """Path of the file, resolved against the workspace root."""
    LOCATION = "location"
    """Location of the first character of the match."""
    TEXT = "text"
    """The text that `pattern` matched, in full, however long it is."""


def build_search_match_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class SearchMatch:
    """A match of `pattern` in a line of a file."""

    path: Path
    """Path of the file, resolved against the workspace root."""
    location: SourceLocation
    """Location of the first character of the match."""
    text: str
    """The text that `pattern` matched, in full, however long it is."""
    CONVERTER: ClassVar[Converter] = build_search_match_converter()

    @staticmethod
    def access() -> dict[SearchMatchField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class SearchResultField(StrEnum):
    MATCHES = "matches"
    """The matches, ordered by path, then by line, then by position in the line."""
    TRUNCATED = "truncated"
    """Whether more matches exist than were returned, because the search reached `limit` or the cap on matches."""
    DENIED = "denied"
    """Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them."""


def build_search_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class SearchResult:
    """The matches found by a search."""

    matches: list[SearchMatch]
    """The matches, ordered by path, then by line, then by position in the line."""
    truncated: bool
    """Whether more matches exist than were returned, because the search reached `limit` or the cap on matches."""
    denied: list[Path]
    """Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them."""
    CONVERTER: ClassVar[Converter] = build_search_result_converter()

    @staticmethod
    def access() -> dict[SearchResultField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


def build_search_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class SearchError(Exception):
    """The base error class for `search` errors."""

    CONVERTER: ClassVar[Converter] = build_search_error_converter()

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class InvalidPatternErrorField(StrEnum):
    PATTERN = "pattern"
    """The `pattern` the call was made with."""


def build_invalid_pattern_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class InvalidPatternError(SearchError):
    """`pattern` is not a valid regular expression."""

    pattern: str
    """The `pattern` the call was made with."""
    CONVERTER: ClassVar[Converter] = build_invalid_pattern_error_converter()

    @override
    def __str__(self: Self) -> str:
        return f"{self.pattern} is not a valid regular expression"

    @staticmethod
    def access() -> dict[InvalidPatternErrorField, Access]:
        return {}
