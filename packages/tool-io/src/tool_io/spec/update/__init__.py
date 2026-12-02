# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self, override

from sandbox.spec import Access

from ..errors import InvalidInput
from ..source_location import SourceSpan


class UpdateInputField(StrEnum):
    PATH = "path"
    """Path of the file to update. A relative path is resolved against the workspace root. The file is read and rewritten in full, however large it is."""
    OLD_STRING = "old_string"
    """The exact text to replace, matched character for character, including whitespace and indentation."""
    NEW_STRING = "new_string"
    """The text to put in place of `old_string`. Must differ from `old_string`."""
    SPAN = "span"
    """The range of the file to update over, as in the `span` of a read. Only occurrences of `old_string` that lie wholly inside it are replaced. The whole file is updated over when omitted."""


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

    @staticmethod
    def access() -> dict[UpdateInputField, Access]:
        return {
            UpdateInputField.PATH: Access.WRITE,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        for key in data:
            if key not in ("path", "old_string", "new_string", "span"):
                raise InvalidInput(field=key, expected="absent")
        if "path" not in data:
            raise InvalidInput(field="path", expected="present")
        path_value: object = data["path"]
        if not isinstance(path_value, str):
            raise InvalidInput(field="path", expected="a string")
        if "old_string" not in data:
            raise InvalidInput(field="old_string", expected="present")
        old_string_value: object = data["old_string"]
        if not isinstance(old_string_value, str):
            raise InvalidInput(field="old_string", expected="a string")
        if "new_string" not in data:
            raise InvalidInput(field="new_string", expected="present")
        new_string_value: object = data["new_string"]
        if not isinstance(new_string_value, str):
            raise InvalidInput(field="new_string", expected="a string")
        span_value: object = data.get("span")
        span_parsed: SourceSpan | None = None
        if span_value is not None:
            if not isinstance(span_value, dict):
                raise InvalidInput(field="span", expected="an object")
            try:
                span_parsed: SourceSpan | None = SourceSpan.parse(span_value)
            except InvalidInput as error:
                raise InvalidInput(
                    field=f"span.{error.field}", expected=error.expected
                ) from None
        return cls(
            path=Path(path_value),
            old_string=old_string_value,
            new_string=new_string_value,
            span=span_parsed,
        )


class UpdateResultField(StrEnum):
    PATH = "path"
    """The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0."""
    REPLACEMENTS = "replacements"
    """Number of occurrences of `old_string` that were replaced."""


@dataclass(kw_only=True)
class UpdateResult:
    """The outcome of a successful update."""

    path: Path
    """The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0."""
    replacements: int
    """Number of occurrences of `old_string` that were replaced."""

    @staticmethod
    def access() -> dict[UpdateResultField, Access]:
        return {}


@dataclass(kw_only=True)
class UpdateError(Exception):
    """The base error class for `update` errors."""


class NoChangeField(StrEnum):
    TEXT = "text"
    """The text that `old_string` and `new_string` were both given."""


@dataclass(kw_only=True)
class NoChange(UpdateError):
    """`old_string` and `new_string` are the same, so the update would change nothing."""

    text: str
    """The text that `old_string` and `new_string` were both given."""

    @override
    def __str__(self: Self) -> str:
        return f"old_string and new_string are both {self.text}"

    @staticmethod
    def access() -> dict[NoChangeField, Access]:
        return {}


@dataclass(kw_only=True)
class EmptyOldString(UpdateError):
    """`old_string` is empty, so there is no text to find."""

    @override
    def __str__(self: Self) -> str:
        return "old_string must not be empty"
