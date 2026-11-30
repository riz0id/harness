# Generated from TypeSpec. Do not edit.

from ..read import ReadInput, ReadInputField, ReadResult
from ..search import SearchInput, SearchInputField, SearchResult
from ..update import UpdateInput, UpdateInputField, UpdateResult
from ..write import WriteInput, WriteInputField, WriteResult
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import replace
from enum import StrEnum
from functools import wraps
from sandbox import Sandbox
from sandbox.spec import Access
from typing import Self


class EditorOp(StrEnum):
    READ = "read"
    """Read a range of text from a text file in the workspace."""
    UPDATE = "update"
    """Replace exact text in a text file in the workspace."""
    WRITE = "write"
    """Create a text file, or replace all of the text in one, in the workspace."""
    SEARCH = "search"
    """Search the files in the workspace whose paths match a glob for the lines that match a regular expression."""


class Editor(ABC):
    """Reads, searches, writes, and replaces text in text files in the workspace."""

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    @staticmethod
    def access() -> dict[EditorOp, dict[ReadInputField, Access] | dict[UpdateInputField, Access] | dict[WriteInputField, Access] | dict[SearchInputField, Access]]:
        return {
            EditorOp.READ: ReadInput.access(),
            EditorOp.UPDATE: UpdateInput.access(),
            EditorOp.WRITE: WriteInput.access(),
            EditorOp.SEARCH: SearchInput.access(),
        }

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "read" in cls.__dict__ and not getattr(cls.__dict__["read"], "__isabstractmethod__", False):
            setattr(cls, "read", check_read(cls.__dict__["read"]))
        if "update" in cls.__dict__ and not getattr(cls.__dict__["update"], "__isabstractmethod__", False):
            setattr(cls, "update", check_update(cls.__dict__["update"]))
        if "write" in cls.__dict__ and not getattr(cls.__dict__["write"], "__isabstractmethod__", False):
            setattr(cls, "write", check_write(cls.__dict__["write"]))

    @abstractmethod
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """Read a range of text from a text file in the workspace."""

    @abstractmethod
    def update(self: Self, arguments: UpdateInput) -> UpdateResult:
        """Replace exact text in a text file in the workspace."""

    @abstractmethod
    def write(self: Self, arguments: WriteInput) -> WriteResult:
        """Create a text file, or replace all of the text in one, in the workspace."""

    @abstractmethod
    def search(self: Self, arguments: SearchInput) -> SearchResult:
        """Search the files in the workspace whose paths match a glob for the lines that match a regular expression."""


def check_read(read: Callable[[Editor, ReadInput], ReadResult]) -> Callable[[Editor, ReadInput], ReadResult]:
    @wraps(read)
    def checked(self: Editor, arguments: ReadInput) -> ReadResult:
        resolved: ReadInput = replace(arguments, path=self.sandbox.check(arguments.path, Access.READ))
        return read(self, resolved)

    return checked


def check_update(update: Callable[[Editor, UpdateInput], UpdateResult]) -> Callable[[Editor, UpdateInput], UpdateResult]:
    @wraps(update)
    def checked(self: Editor, arguments: UpdateInput) -> UpdateResult:
        resolved: UpdateInput = replace(arguments, path=self.sandbox.check(arguments.path, Access.WRITE))
        return update(self, resolved)

    return checked


def check_write(write: Callable[[Editor, WriteInput], WriteResult]) -> Callable[[Editor, WriteInput], WriteResult]:
    @wraps(write)
    def checked(self: Editor, arguments: WriteInput) -> WriteResult:
        resolved: WriteInput = replace(arguments, path=self.sandbox.check(arguments.path, Access.WRITE))
        return write(self, resolved)

    return checked
