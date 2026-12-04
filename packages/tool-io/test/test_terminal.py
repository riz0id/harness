import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, FileEntry, Sandbox
from tool_io.spec.tools.terminal.run import (
    RunInput,
    RunResult,
    ShellError,
    TimedOut,
)
from tool_io.tools import terminal as implementation
from tool_io.tools.terminal import Terminal

LINES: st.SearchStrategy[list[str]] = st.lists(st.text("abc ", max_size=8), max_size=4)
VALUES: st.SearchStrategy[str] = st.text("abc xyz", max_size=8)


def lines_text(lines: list[str]) -> str:
    return "".join(f"{line}\n" for line in lines)


@settings(max_examples=20, deadline=None)
@given(LINES, st.booleans())
def test_run_runs_shell_source(lines: list[str], number: bool) -> None:
    expected: str = "".join(
        f"{index:6}\t{line}\n" if number else f"{line}\n"
        for index, line in enumerate(lines, start=1)
    )

    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_text(lines_text(lines))
        terminal: Terminal = Terminal(
            Sandbox(root, [FileEntry(root / "file", Access.READ)])
        )
        result: RunResult = terminal.run(
            RunInput.parse({"source": f"cat {'-n ' if number else ''}file"})
        )

    assert result == RunResult(
        exit_code=0,
        stdout=expected,
        stdout_truncated=False,
        stderr="",
        stderr_truncated=False,
    )


@settings(max_examples=20, deadline=None)
@given(VALUES)
def test_variables_persist_across_calls(value: str) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        terminal: Terminal = Terminal(
            Sandbox(root, [DirectoryEntry(root, Access.WRITE)])
        )
        terminal.run(RunInput.parse({"source": f"NAME='{value}'"}))
        terminal.run(RunInput.parse({"source": 'cat "$NAME" > out 2>&1'}))

        assert terminal.runtime.variables["NAME"] == value
        assert (root / "out").exists()


@given(st.sampled_from(["cat |", "cat 'x", "cat $(x)", "nope", "cat $UNSET_X", "[ a"]))
def test_a_source_that_cannot_run_is_a_shell_error(source: str) -> None:
    with tempfile.TemporaryDirectory() as directory:
        terminal: Terminal = Terminal(Sandbox(Path(directory)))

        with pytest.raises(ShellError):
            terminal.run(RunInput.parse({"source": source}))


@settings(max_examples=20, deadline=None)
@given(st.sampled_from(["cat file", "cat < file", "cat /etc/hosts > file"]))
def test_run_checks_the_paths_of_the_source(source: str) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_text("")
        terminal: Terminal = Terminal(Sandbox(root))

        with pytest.raises(PermissionError):
            terminal.run(RunInput.parse({"source": source}))


@settings(max_examples=2, deadline=None)
@given(st.sampled_from(["while true; do true; done", "until false; do true; done"]))
def test_a_source_past_its_timeout_times_out(source: str) -> None:
    with tempfile.TemporaryDirectory() as directory:
        terminal: Terminal = Terminal(Sandbox(Path(directory)))

        with pytest.raises(TimedOut):
            terminal.run(RunInput.parse({"source": source, "timeout": 1}))


@settings(max_examples=20, deadline=None)
@given(st.text("abc \n", max_size=16))
def test_run_returns_stdout_at_or_under_max_characters_whole(text: str) -> None:
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_CHARACTERS", 16),
        patch.object(implementation, "MAX_BYTES", 64),
    ):
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_bytes(text.encode("utf-8"))
        terminal: Terminal = Terminal(
            Sandbox(root, [FileEntry(root / "file", Access.READ)])
        )
        result: RunResult = terminal.run(RunInput.parse({"source": "cat file"}))

    assert result == RunResult(
        exit_code=0,
        stdout=text,
        stdout_truncated=False,
        stderr="",
        stderr_truncated=False,
    )


@settings(max_examples=20, deadline=None)
@given(st.text("abc \n", min_size=17, max_size=200))
def test_run_truncates_stdout_past_max_characters(text: str) -> None:
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_CHARACTERS", 16),
        patch.object(implementation, "MAX_BYTES", 64),
    ):
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_bytes(text.encode("utf-8"))
        terminal: Terminal = Terminal(
            Sandbox(root, [FileEntry(root / "file", Access.READ)])
        )
        result: RunResult = terminal.run(RunInput.parse({"source": "cat file"}))

    assert result.stdout == text[:16]
    assert result.stdout_truncated is True


@settings(max_examples=20, deadline=None)
@given(st.text("abc \n", min_size=17, max_size=200))
def test_run_truncates_stderr_past_max_characters(text: str) -> None:
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_CHARACTERS", 16),
        patch.object(implementation, "MAX_BYTES", 64),
    ):
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_bytes(text.encode("utf-8"))
        terminal: Terminal = Terminal(
            Sandbox(root, [FileEntry(root / "file", Access.READ)])
        )
        result: RunResult = terminal.run(RunInput.parse({"source": "cat file 1>&2"}))

    assert result.stdout == ""
    assert result.stdout_truncated is False
    assert result.stderr == text[:16]
    assert result.stderr_truncated is True
