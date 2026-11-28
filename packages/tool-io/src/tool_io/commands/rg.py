# Generated from TypeSpec. Do not edit.

import argparse
import re
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from functools import wraps
from pathlib import Path
from typing import Literal, Self

from sandbox import Access, Sandbox

from .. import cli
from .result import CommandResult


class ByteSizeSuffix(StrEnum):
    K = "K"
    M = "M"
    G = "G"

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        match text:
            case "K":
                return cls.K
            case "M":
                return cls.M
            case "G":
                return cls.G
            case _:
                raise cli.UsageError(f"invalid ByteSizeSuffix: {text}")


@dataclass(kw_only=True)
class ByteSize:
    """Accepts suffixes of K, M or G. If no suffix is provided the input is treated as bytes."""
    n: int
    suffix: ByteSizeSuffix | None = None

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        found: re.Match[str] | None = re.fullmatch("(?P<n>[0-9]+)(?P<suffix>(?:K|M|G))?", text)
        if found is None:
            raise cli.UsageError(f"invalid ByteSize: {text}")
        return cls(
            n=cli.integer(found.group("n"), 0, None, "n"),
            suffix=None if found.group("suffix") is None else ByteSizeSuffix.from_text(found.group("suffix")),
        )

    def to_text(self: Self) -> str:
        return "".join(
            [
                str(self.n),
                "" if self.suffix is None else self.suffix.value,
            ]
        )


@dataclass(kw_only=True)
class ColorStyle:
    attribute: str
    value: str

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        found: re.Match[str] | None = re.fullmatch("(?P<attribute>.+?):(?P<value>.+)", text)
        if found is None:
            raise cli.UsageError(f"invalid ColorStyle: {text}")
        return cls(
            attribute=found.group("attribute"),
            value=found.group("value"),
        )

    def to_text(self: Self) -> str:
        return "".join(
            [
                self.attribute,
                ":",
                self.value,
            ]
        )


@dataclass(kw_only=True)
class ColorSpec:
    """The format of the flag is {type}:{attribute}:{value}."""
    type: str
    style: Literal["none"] | ColorStyle

    @classmethod
    def from_text(cls: type[Self], text: str) -> Self:
        found: re.Match[str] | None = re.fullmatch("(?P<type>.+?):(?P<style>(?:none|.+))", text)
        if found is None:
            raise cli.UsageError(f"invalid ColorSpec: {text}")
        return cls(
            type=found.group("type"),
            style=(found.group("style") if found.group("style") in ("none",) else ColorStyle.from_text(found.group("style"))),
        )

    def to_text(self: Self) -> str:
        return "".join(
            [
                self.type,
                ":",
                (self.style if isinstance(self.style, str) else self.style.to_text()),
            ]
        )


@dataclass(kw_only=True)
class Search:
    pattern: str
    """A regular expression used for searching. To match a pattern
    beginning with a dash, use the -e/--regexp flag."""
    path: list[str] = field(default_factory=list)
    """A file or directory to search. Directories are searched
    recursively. File paths specified on the command line
    override glob and ignore rules."""


@dataclass(kw_only=True)
class SearchByOption:
    path: list[str] = field(default_factory=list)
    """A file or directory to search."""


RG_FLAGS: tuple[cli.Flag, ...] = (
    cli.Flag(spellings=("-e", "--regexp"), takes="required", implicit=None),
    cli.Flag(spellings=("-z", "--search-zip"), takes="none", implicit=None),
    cli.Flag(spellings=("--engine",), takes="required", implicit=None),
    cli.Flag(spellings=("--no-unicode",), takes="none", implicit=None),
    cli.Flag(spellings=("-P", "--pcre2"), takes="none", implicit=None),
    cli.Flag(spellings=("--auto-hybrid-regex",), takes="none", implicit=None),
    cli.Flag(spellings=("-d", "--max-depth", "--maxdepth"), takes="required", implicit=None),
    cli.Flag(spellings=("--max-filesize",), takes="required", implicit=None),
    cli.Flag(spellings=("-u", "--unrestricted"), takes="none", implicit=None),
    cli.Flag(spellings=("--color",), takes="required", implicit=None),
    cli.Flag(spellings=("--colors",), takes="required", implicit=None),
)


RG_FORMS: tuple[cli.Form[Search | SearchByOption], ...] = (
    cli.Form(name="Search", slots=(cli.Slot(minimum=1, maximum=1), cli.Slot(minimum=0, maximum=None)), build=lambda slots: Search(pattern=slots[0][0], path=slots[1]), requires=None),
    cli.Form(name="SearchByOption", slots=(cli.Slot(minimum=0, maximum=None),), build=lambda slots: SearchByOption(path=slots[0]), requires=lambda options: bool(options.regexp)),
)


@dataclass(kw_only=True)
class RgOptions:
    regexp: list[str] = field(default_factory=list)
    """A pattern to search for. This option can be provided multiple
    times, where all patterns given are searched, in addition to
    any patterns provided by -f/--file."""
    search_zip: bool | None = None
    """Search in compressed files."""
    engine: str | None = None
    """Specify which regular expression engine to use."""
    no_unicode: bool | None = None
    """Disable Unicode mode."""
    pcre2: bool | None = None
    """Use PCRE2 for matching."""
    auto_hybrid_regex: bool | None = None
    """Use PCRE2 if appropriate."""
    max_depth: int | None = None
    """Descend at most NUM directories."""
    max_filesize: ByteSize | None = None
    """Ignore files larger than NUM in size. This does not apply to directories."""
    unrestricted: int = 0
    """This flag reduces the level of "smart" filtering. Repeated uses (up to 3) reduces the filtering even more."""
    color: str | None = None
    """This flag controls when to use colors."""
    colors: list[ColorSpec] = field(default_factory=list)
    """This flag specifies color settings for use in the output."""


@dataclass(kw_only=True)
class RgInvocation:
    options: RgOptions
    form: Search | SearchByOption
    notes: list[str] = field(default_factory=list)


def build_rg_parser() -> cli.Parser:
    parser: cli.Parser = cli.Parser(prog="rg")
    parser.add_argument("-e", "--regexp", dest="regexp", action="append", type=lambda text: text, default=None)
    parser.add_argument("-z", "--search-zip", dest="search_zip", action="store_const", const=True, default=None)
    parser.add_argument("--no-search-zip", dest="search_zip", action="store_const", const=False, default=None)
    parser.add_argument("--engine", dest="engine", type=lambda text: text, default=None)
    parser.add_argument("--no-unicode", dest="no_unicode", action="store_const", const=True, default=None)
    parser.add_argument("--unicode", dest="no_unicode", action="store_const", const=False, default=None)
    parser.add_argument("-P", "--pcre2", dest="pcre2", action="store_const", const=True, default=None)
    parser.add_argument("--auto-hybrid-regex", dest="auto_hybrid_regex", action=cli.Deprecated, message="DEPRECATED")
    parser.add_argument("--no-auto-hybrid-regex", dest="auto_hybrid_regex", action="store_const", const=False, default=None)
    parser.add_argument("-d", "--max-depth", "--maxdepth", dest="max_depth", type=lambda text: cli.integer(text, 0, None, "max-depth"), default=None)
    parser.add_argument("--max-filesize", dest="max_filesize", type=lambda text: ByteSize.from_text(text), default=None)
    parser.add_argument("-u", "--unrestricted", dest="unrestricted", action="count", default=None)
    parser.add_argument("--color", dest="color", type=lambda text: text, default=None)
    parser.add_argument("--colors", dest="colors", action="append", type=lambda text: ColorSpec.from_text(text), default=None)
    parser.add_argument("operands", nargs="*")
    return parser


def parse_rg(argv: Sequence[str]) -> RgInvocation:
    namespace: argparse.Namespace = build_rg_parser().parse_intermixed_args(cli.normalize(argv, RG_FLAGS))
    options: RgOptions = RgOptions(
        regexp=namespace.regexp or [],
        search_zip=namespace.search_zip,
        engine=namespace.engine,
        no_unicode=namespace.no_unicode,
        pcre2=namespace.pcre2,
        auto_hybrid_regex=namespace.auto_hybrid_regex,
        max_depth=namespace.max_depth,
        max_filesize=namespace.max_filesize,
        unrestricted=namespace.unrestricted or 0,
        color=namespace.color,
        colors=namespace.colors or [],
    )
    if options.unrestricted > 3:
        raise cli.UsageError("unrestricted is repeated more than 3 times")
    form: Search | SearchByOption = cli.select_form(RG_FORMS, namespace.operands, options)
    return RgInvocation(options=options, form=form, notes=namespace.notes)


def render_rg(invocation: RgInvocation) -> list[str]:
    argv: list[str] = []
    options: RgOptions = invocation.options
    for item in options.regexp:
        argv.append(cli.attached("--regexp", item))
    if options.search_zip is not None:
        argv.append("--search-zip" if options.search_zip else "--no-search-zip")
    if options.engine is not None:
        argv.append(cli.attached("--engine", options.engine))
    if options.no_unicode is not None:
        argv.append("--no-unicode" if options.no_unicode else "--unicode")
    if options.pcre2:
        argv.append("--pcre2")
    if options.auto_hybrid_regex is not None:
        argv.append("--auto-hybrid-regex" if options.auto_hybrid_regex else "--no-auto-hybrid-regex")
    if options.max_depth is not None:
        argv.append(cli.attached("--max-depth", str(options.max_depth)))
    if options.max_filesize is not None:
        argv.append(cli.attached("--max-filesize", options.max_filesize.to_text()))
    argv.extend(["--unrestricted"] * options.unrestricted)
    if options.color is not None:
        argv.append(cli.attached("--color", options.color))
    for item in options.colors:
        argv.append(cli.attached("--colors", item.to_text()))
    form: Search | SearchByOption = invocation.form
    if isinstance(form, Search):
        argv.append(form.pattern)
        argv.extend(form.path)
    elif isinstance(form, SearchByOption):
        argv.extend(form.path)
    return argv


def check_search(sandbox: Sandbox, value: Search) -> None:
    for item in value.path:
        sandbox.check(Path(item), Access.READ)


def check_search_by_option(sandbox: Sandbox, value: SearchByOption) -> None:
    for item in value.path:
        sandbox.check(Path(item), Access.READ)


def check_rg(sandbox: Sandbox, invocation: RgInvocation) -> None:
    form: Search | SearchByOption = invocation.form
    if isinstance(form, Search):
        check_search(sandbox, form)
    elif isinstance(form, SearchByOption):
        check_search_by_option(sandbox, form)


class Rg(ABC):
    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__ and not getattr(cls.__dict__["run"], "__isabstractmethod__", False):
            setattr(cls, "run", checked_rg(cls.__dict__["run"]))

    @abstractmethod
    def run(self: Self, invocation: RgInvocation) -> CommandResult: ...


def checked_rg(run: Callable[[Rg, RgInvocation], CommandResult]) -> Callable[[Rg, RgInvocation], CommandResult]:
    @wraps(run)
    def checked(self: Rg, invocation: RgInvocation) -> CommandResult:
        check_rg(self.sandbox, invocation)
        return run(self, invocation)

    return checked
