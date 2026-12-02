# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast, override

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_int, structure_str
from ...source_location import SourceSpan


class UpdateInputField(StrEnum):
    PATH = "path"
    """Path of the file to update. A relative path is resolved against the workspace root. The file is read and rewritten in full, however large it is."""
    OLD_STRING = "old_string"
    """The exact text to replace, matched character for character, including whitespace and indentation."""
    NEW_STRING = "new_string"
    """The text to put in place of `old_string`. Must differ from `old_string`."""
    SPAN = "span"
    """The range of the file to update over, as in the `span` of a read. Only occurrences of `old_string` that lie wholly inside it are replaced. The whole file is updated over when omitted."""


def build_update_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    built.register_structure_hook(
        Path, lambda value, kind: Path(structure_str(value, str))
    )
    return built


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
    CONVERTER: ClassVar[Converter] = build_update_input_converter()

    @staticmethod
    def access() -> dict[UpdateInputField, Access]:
        return {
            UpdateInputField.PATH: Access.WRITE,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class UpdateResultField(StrEnum):
    PATH = "path"
    """The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0."""
    REPLACEMENTS = "replacements"
    """Number of occurrences of `old_string` that were replaced."""


def build_update_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class UpdateResult:
    """The outcome of a successful update."""

    path: Path
    """The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0."""
    replacements: int
    """Number of occurrences of `old_string` that were replaced."""
    CONVERTER: ClassVar[Converter] = build_update_result_converter()

    @staticmethod
    def access() -> dict[UpdateResultField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


def build_update_error_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class UpdateError(Exception):
    """The base error class for `update` errors."""

    CONVERTER: ClassVar[Converter] = build_update_error_converter()

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))


class NoChangeField(StrEnum):
    TEXT = "text"
    """The text that `old_string` and `new_string` were both given."""


def build_no_change_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class NoChange(UpdateError):
    """`old_string` and `new_string` are the same, so the update would change nothing."""

    text: str
    """The text that `old_string` and `new_string` were both given."""
    CONVERTER: ClassVar[Converter] = build_no_change_converter()

    @override
    def __str__(self: Self) -> str:
        return f"old_string and new_string are both {self.text}"

    @staticmethod
    def access() -> dict[NoChangeField, Access]:
        return {}


def build_empty_old_string_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    return built


@dataclass(kw_only=True)
class EmptyOldString(UpdateError):
    """`old_string` is empty, so there is no text to find."""

    CONVERTER: ClassVar[Converter] = build_empty_old_string_converter()

    @override
    def __str__(self: Self) -> str:
        return "old_string must not be empty"
