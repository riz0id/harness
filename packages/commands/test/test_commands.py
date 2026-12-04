import os
import tempfile
from pathlib import Path

import click
import pytest
from commands.spec import format_arguments
from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat
from hypothesis import given, settings
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, Sandbox

NAMES: st.SearchStrategy[str] = st.text("abc", min_size=1, max_size=3)
NUMBERS: st.SearchStrategy[str] = st.integers(0, 99).map(str)
WHENS: st.SearchStrategy[str] = st.sampled_from(["always", "never", "auto"])
MODES: st.SearchStrategy[str] = st.sampled_from(["644", "u+x", "go-w"])
CAT_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.sampled_from(["-A", "-b", "-e", "-E", "-n", "-s", "-t", "-T", "-u", "-v"]),
    unique=True,
    max_size=5,
)
LS_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.one_of(
        st.sampled_from(["-a", "-l", "-R", "-r", "-S", "-t"]),
        NAMES.map(lambda name: f"--hide={name}"),
        NUMBERS.map(lambda width: f"--width={width}"),
        WHENS.map(lambda when: f"--color={when}"),
    ),
    max_size=5,
)
GREP_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.one_of(
        st.sampled_from(["-E", "-i", "-n", "-r", "-v", "-w", "-x"]),
        NAMES.map(lambda name: f"--include={name}"),
        NUMBERS.map(lambda count: f"--max-count={count}"),
        WHENS.map(lambda when: f"--color={when}"),
    ),
    max_size=5,
)
CP_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.sampled_from(
        [
            "-a",
            "-b",
            "-R",
            "-s",
            "-u",
            "-v",
            "-x",
            "--backup=numbered",
            "--preserve=mode,timestamps",
        ]
    ),
    unique=True,
    max_size=5,
)
RG_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.one_of(
        st.sampled_from(["-F", "-i", "-n", "-c", "--sort=path"]),
        NAMES.map(lambda glob: f"--glob={glob}"),
        NUMBERS.map(lambda count: f"--max-count={count}"),
        WHENS.map(lambda when: f"--color={when}"),
    ),
    max_size=5,
)
CHMOD_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.sampled_from(["-c", "-f", "-v", "-R", "-H", "--dereference", "--preserve-root"]),
    unique=True,
    max_size=5,
)
MV_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.sampled_from(["-b", "-v", "-u", "--debug", "--backup=numbered", "--no-copy"]),
    unique=True,
    max_size=5,
)
STAT_OPTIONS: st.SearchStrategy[list[str]] = st.lists(
    st.one_of(
        st.sampled_from(["-L", "-f", "-t", "--cached=always", "--cached=never"]),
        NAMES.map(lambda template: f"--format={template}"),
    ),
    max_size=5,
)


@given(CAT_OPTIONS, st.lists(NAMES, max_size=3))
def test_cat_round_trips_through_format_arguments(
    options: list[str], files: list[str]
) -> None:
    parsed: Cat = Cat.parse([*options, *files])

    assert Cat.parse(format_arguments(parsed)) == parsed


@given(LS_OPTIONS, st.lists(NAMES, max_size=3))
def test_ls_round_trips_through_format_arguments(
    options: list[str], files: list[str]
) -> None:
    parsed: Ls = Ls.parse([*options, *files])

    assert Ls.parse(format_arguments(parsed)) == parsed


@given(GREP_OPTIONS, NAMES, st.lists(NAMES, max_size=3))
def test_grep_round_trips_through_format_arguments(
    options: list[str], pattern: str, files: list[str]
) -> None:
    parsed: Grep = Grep.parse([*options, pattern, *files])

    assert Grep.parse(format_arguments(parsed)) == parsed


@given(CP_OPTIONS, st.lists(NAMES, min_size=2, max_size=4))
def test_cp_round_trips_through_format_arguments(
    options: list[str], names: list[str]
) -> None:
    parsed: Cp = Cp.parse([*options, *names])

    assert Cp.parse(format_arguments(parsed)) == parsed


@given(RG_OPTIONS, NAMES, st.lists(NAMES, max_size=3))
def test_rg_round_trips_through_format_arguments(
    options: list[str], pattern: str, paths: list[str]
) -> None:
    parsed: Rg = Rg.parse([*options, pattern, *paths])

    assert Rg.parse(format_arguments(parsed)) == parsed


@given(STAT_OPTIONS, st.lists(NAMES, min_size=1, max_size=3))
def test_stat_round_trips_through_format_arguments(
    options: list[str], files: list[str]
) -> None:
    parsed: Stat = Stat.parse([*options, *files])

    assert Stat.parse(format_arguments(parsed)) == parsed


@given(CHMOD_OPTIONS, MODES, st.lists(NAMES, min_size=1, max_size=3))
def test_chmod_round_trips_through_format_arguments(
    options: list[str], mode: str, files: list[str]
) -> None:
    parsed: Chmod = Chmod.parse([*options, mode, *files])

    assert Chmod.parse(format_arguments(parsed)) == parsed


@given(MV_OPTIONS, st.lists(NAMES, min_size=2, max_size=4))
def test_mv_round_trips_through_format_arguments(
    options: list[str], names: list[str]
) -> None:
    parsed: Mv = Mv.parse([*options, *names])

    assert Mv.parse(format_arguments(parsed)) == parsed


@settings(max_examples=20, deadline=None)
@given(NAMES, NAMES)
def test_ls_recursive_check_refuses_a_subdirectory_it_may_not_read(
    parent: str, child: str
) -> None:
    with tempfile.TemporaryDirectory() as name:
        root: Path = Path(os.path.realpath(name))
        (root / parent / child).mkdir(parents=True)
        sandbox: Sandbox = Sandbox(
            root,
            [
                DirectoryEntry(root / parent, Access.READ),
                DirectoryEntry(root / parent / child, Access.NONE),
            ],
        )

        with pytest.raises(PermissionError):
            Ls.parse(["-R", parent]).check(sandbox)


@settings(max_examples=20, deadline=None)
@given(NAMES, NAMES)
def test_ls_without_recursion_refuses_an_entry_below_its_operand(
    parent: str, child: str
) -> None:
    with tempfile.TemporaryDirectory() as name:
        root: Path = Path(os.path.realpath(name))
        (root / parent / child).mkdir(parents=True)
        sandbox: Sandbox = Sandbox(
            root,
            [
                DirectoryEntry(root / parent, Access.READ),
                DirectoryEntry(root / parent / child, Access.NONE),
            ],
        )

        with pytest.raises(PermissionError):
            Ls.parse([parent]).check(sandbox)

        with pytest.raises(PermissionError):
            Ls.parse([f"{parent}/{child}"]).check(sandbox)


@settings(max_examples=20, deadline=None)
@given(st.lists(st.sampled_from(["-a", "-l", "-R"]), max_size=3))
def test_ls_without_files_checks_the_current_directory(options: list[str]) -> None:
    with tempfile.TemporaryDirectory() as name:
        root: Path = Path(os.path.realpath(name))

        with pytest.raises(PermissionError):
            Ls.parse(options).check(Sandbox(root, []))

        Ls.parse(options).check(Sandbox(root, [DirectoryEntry(root, Access.READ)]))


@settings(max_examples=20, deadline=None)
@given(NAMES)
def test_rg_without_paths_checks_the_current_directory(pattern: str) -> None:
    with tempfile.TemporaryDirectory() as name:
        root: Path = Path(os.path.realpath(name))

        with pytest.raises(PermissionError):
            Rg.parse([pattern]).check(Sandbox(root, []))

        Rg.parse([pattern]).check(Sandbox(root, [DirectoryEntry(root, Access.READ)]))


@given(NAMES)
def test_rg_refuses_the_removed_unrestricted_option(pattern: str) -> None:
    with pytest.raises(click.UsageError):
        Rg.parse(["-u", pattern])


@given(NAMES, NAMES)
def test_cp_refuses_the_removed_link_option(source: str, dest: str) -> None:
    with pytest.raises(click.UsageError):
        Cp.parse(["-l", source, dest])


@given(NAMES)
def test_grep_refuses_the_removed_recursive_option(pattern: str) -> None:
    with pytest.raises(click.UsageError):
        Grep.parse(["-R", pattern])
