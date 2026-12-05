import os
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

import pytest
from commands.spec.cat import Cat
from commands.spec.grep import Grep
from hypothesis import given, settings
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, FileEntry, Sandbox, SandboxEntry
from shell_lang import (
    COMMANDS,
    AndOrOp,
    CommandFinished,
    CommandRefused,
    CommandStarted,
    DeadlineExceeded,
    Event,
    InvalidArguments,
    Runtime,
    UnknownCommand,
    UnsetVariable,
    parse,
    run,
)

ALL: Access = Access.WRITE | Access.EXECUTE
SECONDS: float = 30.0
VALUES: st.SearchStrategy[str] = st.text(
    st.characters(exclude_characters="'\x00", exclude_categories=["Cs"]),
    max_size=10,
)
NAMES: st.SearchStrategy[str] = st.from_regex(r"[A-Z][A-Z0-9_]{0,5}", fullmatch=True)
LINES: st.SearchStrategy[list[str]] = st.lists(st.text("abc ", max_size=6), max_size=5)
ITEMS: st.SearchStrategy[list[str]] = st.lists(
    st.text("abcd", min_size=1, max_size=3), min_size=1, max_size=5
)


def execute(
    root: Path,
    entries: list[SandboxEntry],
    source: str,
    seconds: float = SECONDS,
    events: list[Event] | None = None,
) -> tuple[int, str, str, Runtime]:
    runtime: Runtime = Runtime(
        sandbox=Sandbox(root, entries),
        commands=COMMANDS,
        variables={"PATH": os.environ["PATH"]},
        listeners=[] if events is None else [events.append],
    )

    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        status: int = run(
            runtime,
            parse(source),
            stdout.fileno(),
            stderr.fileno(),
            time.monotonic() + seconds,
        )
        stdout.seek(0)
        stderr.seek(0)

        return (
            status,
            stdout.read().decode(),
            stderr.read().decode(),
            runtime,
        )


def directory() -> tempfile.TemporaryDirectory[str]:
    return tempfile.TemporaryDirectory()


def realpath(name: str) -> Path:
    return Path(os.path.realpath(name))


def lines_text(lines: list[str]) -> str:
    return "".join(f"{line}\n" for line in lines)


def script(name: str) -> str:
    return (Path(__file__).parent / "scripts" / name).read_text()


def write_files(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).write_text(text)


@given(VALUES)
def test_an_assigned_variable_expands_to_its_value(value: str) -> None:
    with directory() as name:
        _, _, _, runtime = execute(realpath(name), [], f"X='{value}' ; Y=\"$X\"")

    assert runtime.variables["Y"] == value


@settings(max_examples=20, deadline=None)
@given(VALUES)
def test_a_prefix_assignment_does_not_persist(value: str) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("")
        status, _, _, runtime = execute(
            root, [DirectoryEntry(root, ALL)], f"X='{value}' cat f"
        )

    assert status == 0
    assert "X" not in runtime.variables


@given(NAMES)
def test_an_unset_variable_is_an_error(variable: str) -> None:
    with directory() as name, pytest.raises(UnsetVariable):
        execute(realpath(name), [], f"Y=${variable}")


@given(st.booleans())
def test_the_status_variable_is_the_last_status(succeeds: bool) -> None:
    with directory() as name:
        _, _, _, runtime = execute(
            realpath(name), [], f"{'true' if succeeds else 'false'} ; S=$?"
        )

    assert runtime.variables["S"] == ("0" if succeeds else "1")


@given(st.booleans(), st.lists(st.tuples(st.sampled_from([*AndOrOp]), st.booleans())))
def test_and_or_runs_pipelines_by_status(
    first: bool, rest: list[tuple[AndOrOp, bool]]
) -> None:
    expected: int = 0 if first else 1

    for op, succeeds in rest:
        if (expected == 0) == (op == AndOrOp.AND):
            expected: int = 0 if succeeds else 1

    source: str = ("true" if first else "false") + "".join(
        f" {op} {'true' if succeeds else 'false'}" for op, succeeds in rest
    )

    with directory() as name:
        status, _, _, _ = execute(realpath(name), [], source)

    assert status == expected


@settings(max_examples=20, deadline=None)
@given(LINES)
def test_a_pipeline_joins_commands(lines: list[str]) -> None:
    matching: list[str] = [line for line in lines if "a" in line]

    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text(lines_text(lines))
        status, stdout, _, _ = execute(
            root, [DirectoryEntry(root, ALL)], "cat f | grep a"
        )

    assert stdout == lines_text(matching)
    assert status == (0 if matching else 1)


@settings(max_examples=20, deadline=None)
@given(LINES)
def test_redirections_write_append_and_read_files(lines: list[str]) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text(lines_text(lines))
        _, stdout, _, _ = execute(
            root,
            [DirectoryEntry(root, ALL)],
            "cat f > g ; cat f >> g ; cat < g",
        )

    assert stdout == lines_text(lines) * 2


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat f > g", "cat < g", "cat f 2> g"]))
def test_a_denied_redirection_is_refused(source: str) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("")
        (root / "g").write_text("")

        with pytest.raises(PermissionError):
            execute(root, [FileEntry(root / "f", Access.READ)], source)


@given(ITEMS)
def test_for_walks_its_items_with_break_and_continue(items: list[str]) -> None:
    expected: str = ""

    for item in items:
        if item == "b":
            continue
        if item == "c":
            break
        expected: str = expected + item

    source: str = (
        f"Y= ; for X in {' '.join(items)}; do "
        'if [ "$X" = b ]; then continue; fi ; '
        'if [ "$X" = c ]; then break; fi ; '
        'Y="$Y$X" ; done'
    )

    with directory() as name:
        _, _, _, runtime = execute(realpath(name), [], source)

    assert runtime.variables["Y"] == expected
    assert runtime.variables["X"] == next(
        (item for item in items if item == "c"), items[-1]
    )


@given(st.integers(0, 5), st.booleans())
def test_while_and_until_loop_until_their_condition_changes(
    count: int, until: bool
) -> None:
    target: str = "a" * count
    condition: str = (
        f'until [ "$X" = "{target}" ]' if until else f'while [ "$X" != "{target}" ]'
    )

    with directory() as name:
        _, _, _, runtime = execute(
            realpath(name), [], f'X= ; {condition}; do X="${{X}}a"; done'
        )

    assert runtime.variables["X"] == target


@given(st.booleans(), st.booleans())
def test_if_chooses_the_first_branch_that_holds(first: bool, second: bool) -> None:
    expected: str = "1" if first else "2" if second else "3"
    source: str = (
        f"if {'true' if first else 'false'}; then R=1; "
        f"elif {'true' if second else 'false'}; then R=2; "
        "else R=3; fi"
    )

    with directory() as name:
        _, _, _, runtime = execute(realpath(name), [], source)

    assert runtime.variables["R"] == expected


@given(VALUES, VALUES)
def test_test_compares_strings(left: str, right: str) -> None:
    source: str = (
        f"[ '{left}' = '{right}' ] ; A=$? ; "
        f"test '{left}' != '{right}' ; B=$? ; "
        f"[ -n '{left}' ] ; C=$? ; "
        f"test -z '{left}' ; D=$?"
    )

    with directory() as name:
        _, _, _, runtime = execute(realpath(name), [], source)

    assert [runtime.variables[key] for key in "ABCD"] == [
        "0" if left == right else "1",
        "0" if left != right else "1",
        "0" if left != "" else "1",
        "0" if left == "" else "1",
    ]


@given(st.integers(-99, 99), st.integers(-99, 99))
def test_test_compares_integers(left: int, right: int) -> None:
    operators: dict[str, bool] = {
        "-eq": left == right,
        "-ne": left != right,
        "-lt": left < right,
        "-le": left <= right,
        "-gt": left > right,
        "-ge": left >= right,
    }
    source: str = " ; ".join(
        f"[ {left} {operator} {right} ] ; V{index}=$?"
        for index, operator in enumerate(operators)
    )

    with directory() as name:
        _, _, _, runtime = execute(realpath(name), [], source)

    assert [runtime.variables[f"V{index}"] for index in range(len(operators))] == [
        "0" if holds else "1" for holds in operators.values()
    ]


@given(st.text("abc", min_size=1, max_size=3))
def test_an_integer_operator_refuses_text(text: str) -> None:
    with directory() as name, pytest.raises(InvalidArguments):
        execute(realpath(name), [], f"[ {text} -eq 1 ]")


@given(st.booleans(), st.sampled_from(["-e", "-f", "-r", "-s"]))
def test_a_file_test_on_a_denied_path_is_false(granted: bool, operator: str) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("x")
        entries: list[SandboxEntry] = (
            [FileEntry(root / "f", Access.READ)] if granted else []
        )
        status, _, _, _ = execute(root, entries, f"[ {operator} f ]")

    assert status == (0 if granted else 1)


@given(
    st.dictionaries(st.text("ab", min_size=1, max_size=3), st.booleans(), max_size=4)
)
def test_a_glob_expands_to_the_granted_files(files: dict[str, bool]) -> None:
    granted: list[str] = sorted(
        f"{stem}.t" for stem, allowed in files.items() if allowed
    )
    expected: str = "".join(f",{file}" for file in granted) if granted else ",*.t"

    with directory() as name:
        root: Path = realpath(name)

        for stem in files:
            (root / f"{stem}.t").write_text("")

        _, _, _, runtime = execute(
            root,
            [FileEntry(root / file, Access.READ) for file in granted],
            'Y= ; for X in *.t; do Y="$Y,$X"; done',
        )

    assert runtime.variables["Y"] == expected


@given(NAMES.map(str.lower).filter(lambda name: name not in COMMANDS))
def test_an_unknown_command_is_an_error(command: str) -> None:
    with directory() as name, pytest.raises(UnknownCommand):
        execute(realpath(name), [], f"{command} x")


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat --nope", "ls --nope", "mv", "chmod"]))
def test_refused_arguments_start_no_stage_of_the_pipeline(refused: str) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("x")

        with pytest.raises(InvalidArguments):
            execute(root, [DirectoryEntry(root, ALL)], f"cp f g | {refused}")

        assert not (root / "g").exists()


@settings(max_examples=3, deadline=None)
@given(st.floats(0.05, 0.2))
def test_a_loop_past_the_deadline_is_stopped(seconds: float) -> None:
    with directory() as name, pytest.raises(DeadlineExceeded):
        execute(realpath(name), [], "while true; do true; done", seconds)


@settings(max_examples=20, deadline=None)
@given(VALUES)
def test_a_prefix_assignment_is_the_environment_of_its_command(value: str) -> None:
    with (
        directory() as name,
        patch.object(Cat, "start", autospec=True, side_effect=Cat.start) as start,
    ):
        root: Path = realpath(name)
        (root / "f").write_text("")
        status, stdout, stderr, runtime = execute(
            root, [DirectoryEntry(root, ALL)], f"Y=w ; X='{value}' cat f"
        )

    assert status == 0
    assert stdout == ""
    assert stderr == ""
    assert start.call_args.args[3] == {"X": value}
    assert "X" not in runtime.variables
    assert runtime.variables["Y"] == "w"


@given(VALUES)
def test_a_bare_assignment_list_applies_in_order(value: str) -> None:
    with directory() as name:
        status, stdout, stderr, runtime = execute(
            realpath(name), [], f"A='{value}' B=$A"
        )

    assert status == 0
    assert stdout == ""
    assert stderr == ""
    assert runtime.variables["A"] == value
    assert runtime.variables["B"] == value


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat f > g", "cat f >> g"]), LINES)
def test_a_redirection_to_a_file_with_two_links_is_refused(
    source: str, lines: list[str]
) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("x")
        (root / "g").write_text(lines_text(lines))
        os.link(root / "g", root / "h")

        with pytest.raises(PermissionError):
            execute(root, [DirectoryEntry(root, ALL)], source)

        assert (root / "h").read_text() == lines_text(lines)


@settings(max_examples=20, deadline=None)
@given(
    st.sampled_from(["cat f > {}", "cat f >> {}", "cat < {}"]),
    st.text("de", min_size=1, max_size=3),
)
def test_a_redirection_to_a_directory_is_missing(template: str, dirname: str) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("x")
        (root / dirname).mkdir()

        with pytest.raises(FileNotFoundError):
            execute(root, [DirectoryEntry(root, ALL)], template.format(dirname))


@settings(max_examples=20, deadline=None)
@given(LINES, LINES)
def test_an_append_redirection_keeps_the_existing_content(
    initial: list[str], lines: list[str]
) -> None:
    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text(lines_text(lines))
        (root / "g").write_text(lines_text(initial))
        execute(root, [DirectoryEntry(root, ALL)], "cat f >> g")

        assert (root / "g").read_text() == lines_text(initial) + lines_text(lines)


@settings(max_examples=20, deadline=None)
@given(LINES)
def test_rg_ignores_the_config_named_by_its_environment(lines: list[str]) -> None:
    matching: list[str] = [line for line in lines if "a" in line]

    with directory() as name:
        root: Path = realpath(name)
        config: Path = root / "config"
        (root / "f").write_text(lines_text(lines))
        config.write_text("--line-number\n")
        status, stdout, stderr, runtime = execute(
            root,
            [DirectoryEntry(root, ALL)],
            f"RIPGREP_CONFIG_PATH='{config}' rg a f",
        )

    assert stdout == lines_text(matching)
    assert stderr == ""
    assert "RIPGREP_CONFIG_PATH" not in runtime.variables
    assert status == (0 if matching else 1)


@settings(max_examples=20, deadline=None)
@given(
    LINES,
    st.dictionaries(st.text("ab", min_size=1, max_size=3), VALUES, max_size=4),
)
def test_loop_filter_greps_f_and_appends_every_t_file_but_skip(
    lines: list[str], inputs: dict[str, str]
) -> None:
    events: list[Event] = []

    with directory() as name:
        root: Path = realpath(name)
        write_files(
            root,
            {
                "f": lines_text(lines),
                "h": "",
                "skip.t": "skipped",
                **{f"{stem}.t": value for stem, value in inputs.items()},
            },
        )

        execute(
            root,
            [DirectoryEntry(root, ALL)],
            script("loop_filter.sh"),
            events=events,
        )

        matching: str = lines_text([line for line in lines if "a" in line])
        appended: str = "".join(inputs[stem] for stem in sorted(inputs))
        names: list[str] = [f"{stem}.t" for stem in sorted(inputs)]

        assert (root / "g").read_text() == matching
        assert (root / "h").read_bytes() == appended.encode()

        starts: list[tuple[str, list[str]]] = [
            (event.name, event.arguments)
            for event in events
            if isinstance(event, CommandStarted)
        ]
        finishes: list[tuple[str, int]] = [
            (event.name, event.status)
            for event in events
            if isinstance(event, CommandFinished)
        ]

        assert starts == [
            ("cat", ["f"]),
            ("grep", ["a"]),
            *[("cat", [entry]) for entry in names],
        ]
        assert finishes == [
            ("cat", 0),
            ("grep", 0 if any("a" in line for line in lines) else 1),
            *[("cat", 0)] * len(names),
        ]


@settings(max_examples=20, deadline=None)
@given(st.text("ab", min_size=1, max_size=3))
def test_grep_is_started_from_its_command_spec(pattern: str) -> None:
    with (
        directory() as name,
        patch.object(Grep, "start", autospec=True, side_effect=Grep.start) as start,
    ):
        root: Path = realpath(name)
        (root / "f").write_text("")
        execute(root, [DirectoryEntry(root, ALL)], f"grep {pattern} f")

    assert start.call_args.args[0] == Grep.parse([pattern, "f"])


@given(st.text("ab", min_size=1, max_size=3))
def test_grep_refuses_the_recursive_flag_its_spec_omits(pattern: str) -> None:
    with directory() as name, pytest.raises(InvalidArguments):
        execute(realpath(name), [], f"grep -R {pattern} f")


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat", "grep"]))
def test_a_command_emits_its_start_and_its_exit_status(command: str) -> None:
    arguments: list[str] = ["ab", "f"] if command == "grep" else ["f"]
    events: list[Event] = []

    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("ab\n")
        execute(
            root,
            [DirectoryEntry(root, ALL)],
            " ".join([command, *arguments]),
            events=events,
        )

    [started, finished] = events
    assert isinstance(started, CommandStarted)
    assert isinstance(finished, CommandFinished)
    assert (started.name, started.arguments) == (command, arguments)
    assert (finished.name, finished.status) == (command, 0)
    assert started.uuid == finished.uuid


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat f ; cat f", "cat f | grep ab"]))
def test_each_invocation_has_its_own_uuid_shared_with_its_finish(source: str) -> None:
    events: list[Event] = []

    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("ab\n")
        execute(root, [DirectoryEntry(root, ALL)], source, events=events)

    started: list[UUID] = [
        event.uuid for event in events if isinstance(event, CommandStarted)
    ]
    finished: list[UUID] = [
        event.uuid for event in events if isinstance(event, CommandFinished)
    ]

    assert len(set(started)) == 2
    assert sorted(started) == sorted(finished)


@given(st.text("ab", min_size=1, max_size=3))
def test_a_refused_grep_emits_one_refusal_and_no_start(pattern: str) -> None:
    events: list[Event] = []

    with directory() as name, pytest.raises(InvalidArguments):
        execute(realpath(name), [], f"grep -R {pattern} f", events=events)

    [event] = events
    assert isinstance(event, CommandRefused)
    assert isinstance(event.uuid, UUID)
    assert event.name == "grep"
    assert isinstance(event.error, InvalidArguments)


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat f", "grep ab f"]))
def test_a_denied_command_emits_one_refusal_and_no_start(source: str) -> None:
    events: list[Event] = []

    with directory() as name:
        root: Path = realpath(name)
        (root / "f").write_text("")

        with pytest.raises(PermissionError):
            execute(root, [], source, events=events)

    [event] = events
    assert isinstance(event, CommandRefused)
    assert isinstance(event.uuid, UUID)
    assert isinstance(event.error, PermissionError)
