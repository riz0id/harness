# Generated from TypeSpec. Do not edit.

from dataclasses import MISSING, Field, fields
from enum import Flag, StrEnum
from types import UnionType
from typing import Any, Self, get_args, get_origin, override

import click
from click.core import ParameterSource


class EnumChoice(click.Choice[Any]):
    @override
    def normalize_choice(self: Self, choice: object, ctx: click.Context | None) -> str:
        return super().normalize_choice(str(choice), ctx)


class FlagChoice(click.ParamType[Flag]):
    name: str = "flags"

    def __init__(self: Self, flag: type[Flag]) -> None:
        self.flag: type[Flag] = flag

    @override
    def convert(
        self: Self, value: Any, param: click.Parameter | None, ctx: click.Context | None
    ) -> Flag:
        if isinstance(value, self.flag):
            return value
        words: list[str] = str(value).split(",")
        unknown: list[str] = [
            word for word in words if word.upper() not in self.flag.__members__
        ]
        if unknown:
            self.fail(f"{unknown[0]!r} is not a valid attribute", param, ctx)
        combined: Flag = self.flag(0)
        for word in words:
            combined: Flag = combined | self.flag[word.upper()]
        return combined


def parameter(source: Field[Any]) -> click.Parameter:
    kind: Any = (
        get_args(source.type)[0] if isinstance(source.type, UnionType) else source.type
    )
    repeated: bool = get_origin(kind) is list
    element: Any = get_args(kind)[0] if repeated else kind
    settings: dict[str, Any] = {
        "type": FlagChoice(element)
        if isinstance(element, type) and issubclass(element, Flag)
        else EnumChoice(element)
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


def shorthands(source: Field[Any]) -> dict[str, click.Option]:
    return {
        f"{source.name}_{index}": click.Option(
            [spelling, f"{source.name}_{index}"], flag_value=value, default=None
        )
        for index, (spelling, value) in enumerate(
            source.metadata.get("shorthands", {}).items()
        )
    }


def parse_arguments(
    command: type[Any], name: str, arguments: list[str]
) -> dict[str, Any]:
    parameters: dict[str, click.Parameter] = {
        source.name: parameter(source) for source in fields(command)
    }
    options: dict[str, click.Parameter] = {
        key: item for key, item in parameters.items() if isinstance(item, click.Option)
    }
    extras: dict[str, tuple[str, click.Option]] = {
        internal: (source.name, option)
        for source in fields(command)
        for internal, option in shorthands(source).items()
    }
    given: click.Context = click.Command(
        name,
        add_help_option=False,
        params=[*options.values(), *(option for _, option in extras.values())],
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
    for internal, (key, _) in extras.items():
        shorthand: Any = given.params[internal]
        if shorthand is not None:
            values[key] = shorthand if values[key] is None else values[key] | shorthand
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


def format_arguments(command: Any) -> list[str]:
    options: list[str] = []
    positionals: list[str] = []
    for source in fields(command):
        value: Any = getattr(command, source.name)
        short: list[str] = [*source.metadata.get("short_names", [])]
        long: list[str] = [*source.metadata.get("long_names", [])]
        if value is None or ((short or long) and value == source.default):
            continue
        if isinstance(value, bool):
            options.extend(
                [*short, *long][:1]
                if value
                else source.metadata.get("off_names", [])[:1]
            )
            continue
        for item in value if isinstance(value, list) else [value]:
            text: str = (
                ",".join(str(member.name).lower() for member in item)
                if isinstance(item, Flag)
                else str(item)
            )
            if long:
                options.append(f"{long[0]}={text}")
            elif short:
                options.extend([short[0], text])
            else:
                positionals.append(text)
    return [*options, *(["--", *positionals] if positionals else [])]
