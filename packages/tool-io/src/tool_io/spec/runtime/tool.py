# Generated from TypeSpec. Do not edit.

from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any, ClassVar, Self


class Tool[Op: StrEnum, Result](ABC):
    ERRORS: ClassVar[tuple[type[Exception], ...]]

    @staticmethod
    @abstractmethod
    def ops() -> type[Op]: ...

    @staticmethod
    @abstractmethod
    def message_schema() -> list[dict[str, Any]]: ...

    @abstractmethod
    def dispatch(self: Self, op: Op, data: dict[str, object]) -> Result: ...

    @abstractmethod
    def call(self: Self, name: str, data: dict[str, object]) -> dict[str, object]: ...
