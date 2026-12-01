# Generated from TypeSpec. Do not edit.

from dataclasses import MISSING, Field, fields
from enum import StrEnum
from types import UnionType
from typing import Any, Self, get_args, get_origin, override

import click
from click.core import ParameterSource


class EnumChoice(click.Choice[Any]):
    @override
    def normalize_choice(self: Self, choice: object, ctx: click.Context | None) -> str:
        return super().normalize_choice(str(choice), ctx)


def parameter(source: Field[Any]) -> click.Parameter:
    kind: Any = (
        get_args(source.type)[0] if isinstance(source.type, UnionType) else source.type
    )
    repeated: bool = get_origin(kind) is list
    element: Any = get_args(kind)[0] if repeated else kind
    settings: dict[str, Any] = {
        "type": EnumChoice(element)
        if isinstance(element, type) and issubclass(element, StrEnum)
        else element,
        **({} if source.default is MISSING else {"default": source.default}),
    }
    names: list[str] = [
        *source.metadata.get("short_names", []),
        *source.metadata.get("long_names", []),
    ]
    if not names:
        if repeated:
            return click.Argument(
                [source.name],
                nargs=-1,
                required=source.metadata.get("min_items", 0) > 0,
                **settings,
            )
        return click.Argument(
            [source.name], required="unless" in source.metadata or None, **settings
        )
    option: click.Option = click.Option(
        [*names, source.name],
        is_flag=settings["type"] is bool,
        multiple=repeated,
        required=not repeated and source.default is MISSING,
        **settings,
    )
    option.secondary_opts = [*source.metadata.get("off_names", [])]
    return option


def parse_arguments(
    command: type[Any], name: str, arguments: list[str]
) -> dict[str, Any]:
    parameters: dict[str, click.Parameter] = {
        source.name: parameter(source) for source in fields(command)
    }
    options: dict[str, click.Parameter] = {
        key: item for key, item in parameters.items() if isinstance(item, click.Option)
    }
    given: click.Context = click.Command(
        name, add_help_option=False, params=[*options.values()]
    ).make_context(name, [*arguments], allow_extra_args=True)
    positionals: dict[str, click.Parameter] = {
        source.name: parameters[source.name]
        for source in fields(command)
        if source.name not in options
        and not any(
            given.get_parameter_source(option) is ParameterSource.COMMANDLINE
            for option in source.metadata.get("unless", [])
        )
    }
    values: dict[str, Any] = {
        **given.params,
        **click.Command(name, add_help_option=False, params=[*positionals.values()])
        .make_context(name, ["--", *given.args])
        .params,
    }
    empty: dict[str, list[Any] | None] = {
        source.name: None if source.default is None else []
        for source in fields(command)
    }
    return {
        key: [*values[item.name]] or empty[key]
        if item.multiple or item.nargs == -1
        else values[item.name]
        for key, item in {**options, **positionals}.items()
    }
