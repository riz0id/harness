from ..read import ReadInput, ReadResult
from ..search import SearchInput, SearchResult
from ..update import UpdateInput, UpdateResult
from ..write import WriteInput, WriteResult
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import replace
from functools import wraps
from pathlib import Path
from sandbox import Access, Sandbox
from sandbox.spec import Denied, FileNotFound
from typing import Self


class Editor(ABC):
    """Reads and replaces text in text files in the workspace."""

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "read" in cls.__dict__ and not getattr(cls.__dict__["read"], "__isabstractmethod__", False):
            setattr(cls, "read", check_read(cls.__dict__["read"]))
        if "update" in cls.__dict__ and not getattr(cls.__dict__["update"], "__isabstractmethod__", False):
            setattr(cls, "update", check_update(cls.__dict__["update"]))
        if "write" in cls.__dict__ and not getattr(cls.__dict__["write"], "__isabstractmethod__", False):
            setattr(cls, "write", check_write(cls.__dict__["write"]))
        if "search" in cls.__dict__ and not getattr(cls.__dict__["search"], "__isabstractmethod__", False):
            setattr(cls, "search", check_search(cls.__dict__["search"]))

    @abstractmethod
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """Read a range of lines from a text file in the workspace."""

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
        arguments: ReadInput = replace(arguments, path=self.sandbox.check_file(arguments.path, Access.READ))
        try:
            return read(self, arguments)
        except PermissionError as error:
            raise Denied(paths=[Path(error.filename)] if error.filename is not None else [Path(str(arguments.path))])
        except FileNotFoundError as error:
            raise FileNotFound(path=Path(error.filename) if error.filename is not None else Path(str(arguments.path)))

    return checked


def check_update(update: Callable[[Editor, UpdateInput], UpdateResult]) -> Callable[[Editor, UpdateInput], UpdateResult]:
    @wraps(update)
    def checked(self: Editor, arguments: UpdateInput) -> UpdateResult:
        arguments: UpdateInput = replace(arguments, path=self.sandbox.check_file(arguments.path, Access.WRITE))
        try:
            return update(self, arguments)
        except PermissionError as error:
            raise Denied(paths=[Path(error.filename)] if error.filename is not None else [Path(str(arguments.path))])
        except FileNotFoundError as error:
            raise FileNotFound(path=Path(error.filename) if error.filename is not None else Path(str(arguments.path)))

    return checked


def check_write(write: Callable[[Editor, WriteInput], WriteResult]) -> Callable[[Editor, WriteInput], WriteResult]:
    @wraps(write)
    def checked(self: Editor, arguments: WriteInput) -> WriteResult:
        arguments: WriteInput = replace(arguments, path=self.sandbox.check(arguments.path, Access.WRITE))
        try:
            return write(self, arguments)
        except PermissionError as error:
            raise Denied(paths=[Path(error.filename)] if error.filename is not None else [Path(str(arguments.path))])

    return checked


def check_search(search: Callable[[Editor, SearchInput], SearchResult]) -> Callable[[Editor, SearchInput], SearchResult]:
    @wraps(search)
    def checked(self: Editor, arguments: SearchInput) -> SearchResult:
        arguments: SearchInput = replace(arguments, glob=self.sandbox.check_file(arguments.glob, Access.READ))
        try:
            return search(self, arguments)
        except PermissionError as error:
            raise Denied(paths=[Path(error.filename)] if error.filename is not None else [Path(str(arguments.glob))])
        except FileNotFoundError as error:
            raise FileNotFound(path=Path(error.filename) if error.filename is not None else Path(str(arguments.glob)))

    return checked
