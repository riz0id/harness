# Generated from TypeSpec. Do not edit.

from collections.abc import Callable
from typing import Any

from cattrs import Converter
from cattrs.cols import list_structure_factory
from cattrs.v import format_exception


def structure_str(value: object, kind: type[str]) -> str:
    if not isinstance(value, str):
        raise TypeError("must be a string")
    return value


def structure_int(value: object, kind: type[int]) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("must be an integer")
    return value


def structure_bool(value: object, kind: type[bool]) -> bool:
    if not isinstance(value, bool):
        raise TypeError("must be a boolean")
    return value


def structure_list(kind: Any, converter: Converter) -> Callable[[Any, Any], list[Any]]:
    structure: Callable[[Any, Any], list[Any]] = list_structure_factory(kind, converter)

    def checked(value: object, kind: Any) -> list[Any]:
        if not isinstance(value, list):
            raise TypeError("must be a list")
        return structure(value, kind)

    return checked


def describe(error: BaseException, kind: type | None) -> str:
    if isinstance(error, (TypeError, ValueError)) and error.args:
        return str(error)
    if isinstance(error, AttributeError):
        return "must be an object"
    return format_exception(error, kind)
