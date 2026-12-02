# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import ClassVar, Self, cast

from cattrs import BaseValidationError, Converter, transform_error
from sandbox.spec import Access

from ....errors import InvalidInput
from ....runtime.cattrs import describe, structure_int, structure_str
from ...source_location import SourceSpan


class ReadInputField(StrEnum):
    PATH = "path"
    """Path of the file to read. A relative path is resolved against the workspace root."""
    OFFSET = "offset"
    """Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters."""
    LIMIT = "limit"
    """Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it."""


def build_read_input_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    built.register_structure_hook(
        Path, lambda value, kind: Path(structure_str(value, str))
    )
    return built


@dataclass(kw_only=True)
class ReadInput:
    """Arguments for one call of the read tool."""

    path: Path
    """Path of the file to read. A relative path is resolved against the workspace root."""
    offset: int = 0
    """Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters."""
    limit: int = 0
    """Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it."""
    CONVERTER: ClassVar[Converter] = build_read_input_converter()

    def __post_init__(self: Self) -> None:
        if self.offset < 0:
            raise ValueError("offset must be at least 0")
        if self.limit < 0:
            raise ValueError("limit must be at least 0")

    @staticmethod
    def access() -> dict[ReadInputField, Access]:
        return {
            ReadInputField.PATH: Access.READ,
        }

    @classmethod
    def parse(cls, data: dict[str, object]) -> Self:
        try:
            return cls.CONVERTER.structure(data, cls)
        except BaseValidationError as error:
            raise InvalidInput(
                errors=transform_error(error, format_exception=describe)
            ) from None


class ReadResultField(StrEnum):
    PATH = "path"
    """The path that was read, resolved against the workspace root."""
    CONTENT = "content"
    """The text read, covered by `span`."""
    SPAN = "span"
    """Range of `content` in the file. The span ends one past the last character in `content`, which is where a read continues from. Its end equals its start when `content` is empty."""
    TRUNCATED = "truncated"
    """Whether `content` stopped short of the requested range because it reached the size limit."""


def build_read_result_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_unstructure_hook(Path, str)
    return built


@dataclass(kw_only=True)
class ReadResult:
    """A range of text read from a text file."""

    path: Path
    """The path that was read, resolved against the workspace root."""
    content: str
    """The text read, covered by `span`."""
    span: SourceSpan
    """Range of `content` in the file. The span ends one past the last character in `content`, which is where a read continues from. Its end equals its start when `content` is empty."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit."""
    CONVERTER: ClassVar[Converter] = build_read_result_converter()

    @staticmethod
    def access() -> dict[ReadResultField, Access]:
        return {}

    def unstructure(self: Self) -> dict[str, object]:
        return cast(dict[str, object], self.CONVERTER.unstructure(self))
