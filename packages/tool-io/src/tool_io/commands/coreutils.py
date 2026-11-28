# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Access, Sandbox

from .. import cli


class Backup(StrEnum):
    """The version control method may be selected via the --backup option or through the VERSION_CONTROL environment variable."""
    NONE = "none"
    NUMBERED = "numbered"
    EXISTING = "existing"
    SIMPLE = "simple"

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        match text:
            case "none" | "off":
                return cls.NONE
            case "numbered" | "t":
                return cls.NUMBERED
            case "existing" | "nil":
                return cls.EXISTING
            case "simple" | "never":
                return cls.SIMPLE
            case _:
                raise cli.UsageError(f"invalid Backup: {text}")


class Update(StrEnum):
    """UPDATE controls which existing files in the destination are replaced."""
    ALL = "all"
    NONE = "none"
    NONE_FAIL = "none-fail"
    OLDER = "older"

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        match text:
            case "all":
                return cls.ALL
            case "none":
                return cls.NONE
            case "none-fail":
                return cls.NONE_FAIL
            case "older":
                return cls.OLDER
            case _:
                raise cli.UsageError(f"invalid Update: {text}")


@dataclass(kw_only=True)
class Rename:
    source: str
    """File to copy or move."""
    dest: str
    """Destination name."""


@dataclass(kw_only=True)
class MoveInto:
    source: list[str] = field(default_factory=list)
    """Files to copy or move."""
    directory: str
    """Directory to put them in."""


@dataclass(kw_only=True)
class MoveIntoTarget:
    source: list[str] = field(default_factory=list)
    """Files to copy or move."""


TransferForms = Rename | MoveInto | MoveIntoTarget


def check_rename(sandbox: Sandbox, value: Rename) -> None:
    sandbox.check(Path(value.source), Access.WRITE)
    sandbox.check(Path(value.dest), Access.WRITE)


def check_move_into(sandbox: Sandbox, value: MoveInto) -> None:
    for item in value.source:
        sandbox.check(Path(item), Access.WRITE)
    sandbox.check(Path(value.directory), Access.WRITE)


def check_move_into_target(sandbox: Sandbox, value: MoveIntoTarget) -> None:
    for item in value.source:
        sandbox.check(Path(item), Access.WRITE)
