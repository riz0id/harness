# Generated from TypeSpec. Do not edit.

from collections.abc import Callable
from pathlib import Path
from typing import Any, get_origin

from cattrs import Converter
from cattrs.cols import list_structure_factory
from cattrs.v import format_exception
from sandbox import Glob


def structure_str(value: object, kind: type[str]) -> str:
    if not isinstance(value, str):
        raise TypeError("must be a string")
    return value


def structure_int(value: object, kind: type[int]) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("must be an integer")
    return value


def structure_float(value: object, kind: type[float]) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("must be a number")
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


def build_converter() -> Converter:
    built: Converter = Converter(forbid_extra_keys=True)
    built.register_structure_hook(str, structure_str)
    built.register_structure_hook(int, structure_int)
    built.register_structure_hook(float, structure_float)
    built.register_structure_hook(bool, structure_bool)
    built.register_structure_hook(
        Path, lambda value, kind: Path(structure_str(value, str))
    )
    built.register_structure_hook(
        Glob, lambda value, kind: Glob(structure_str(value, str))
    )
    built.register_unstructure_hook(Path, str)
    built.register_structure_hook_factory(
        lambda kind: get_origin(kind) is list, structure_list
    )
    return built
