from abc import ABC, abstractmethod
from collections.abc import Callable
from functools import wraps
from typing import Self

from sandbox import Access, Sandbox

from ..read import ReadInput, ReadResult
from ..update import UpdateInput, UpdateResult


class Editor(ABC):
    """Reads and replaces text in text files in the workspace."""

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "read" in cls.__dict__ and not getattr(
            cls.__dict__["read"], "__isabstractmethod__", False
        ):
            setattr(cls, "read", check_read(cls.__dict__["read"]))
        if "update" in cls.__dict__ and not getattr(
            cls.__dict__["update"], "__isabstractmethod__", False
        ):
            setattr(cls, "update", check_update(cls.__dict__["update"]))

    @abstractmethod
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """Read a range of lines from a text file in the workspace."""

    @abstractmethod
    def update(self: Self, arguments: UpdateInput) -> UpdateResult:
        """Replace exact text in a text file in the workspace."""


def check_read(
    read: Callable[[Editor, ReadInput], ReadResult],
) -> Callable[[Editor, ReadInput], ReadResult]:
    @wraps(read)
    def checked(self: Editor, arguments: ReadInput) -> ReadResult:
        self.sandbox.check(arguments.path, Access.READ)
        return read(self, arguments)

    return checked


def check_update(
    update: Callable[[Editor, UpdateInput], UpdateResult],
) -> Callable[[Editor, UpdateInput], UpdateResult]:
    @wraps(update)
    def checked(self: Editor, arguments: UpdateInput) -> UpdateResult:
        self.sandbox.check(arguments.path, Access.WRITE)
        return update(self, arguments)

    return checked
