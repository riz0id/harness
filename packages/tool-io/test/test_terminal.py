import os
import sys
import tempfile
from pathlib import Path

import pytest
from commands.spec.cat import Cat
from hypothesis import given, settings
from hypothesis import strategies as st
from sandbox import Access, FileEntry, Sandbox
from tool_io.spec.tools.terminal.run import RunInput, RunResult
from tool_io.tools.terminal import Terminal

SCRIPT: str = (
    "import sys; sys.stdout.write(ascii(sys.argv[2:])); sys.exit(int(sys.argv[1]))"
)
ARGUMENTS: st.SearchStrategy[list[str]] = st.lists(
    st.text(
        st.characters(exclude_characters="\x00", exclude_categories=["Cs"]),
        max_size=8,
    ),
    max_size=4,
)
FILES: st.SearchStrategy[list[list[str]]] = st.lists(
    st.lists(st.text("abc ", max_size=8), max_size=4), min_size=1, max_size=3
)


@settings(max_examples=20, deadline=None)
@given(ARGUMENTS, st.integers(0, 255))
def test_run_passes_arguments_through(arguments: list[str], status: int) -> None:
    program: Path = Path(os.path.realpath(sys.executable))
    data: dict[str, object] = {
        "program": str(program),
        "args": ["-c", SCRIPT, str(status), *arguments],
    }

    with tempfile.TemporaryDirectory() as directory:
        terminal: Terminal = Terminal(
            Sandbox(Path(directory), [FileEntry(program, Access.EXECUTE)])
        )
        result: RunResult = terminal.run(RunInput.parse(data))

    assert result.program == program
    assert result.exit_code == status
    assert result.stdout == ascii(arguments)
    assert result.stderr == ""


@settings(max_examples=20, deadline=None)
@given(st.lists(st.text("abc ", max_size=8), max_size=4), st.booleans())
def test_run_runs_a_command(lines: list[str], number: bool) -> None:
    expected: str = "".join(
        f"{index:6}\t{line}\n" if number else f"{line}\n"
        for index, line in enumerate(lines, start=1)
    )

    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        (root / "file").write_text("".join(f"{line}\n" for line in lines))
        terminal: Terminal = Terminal(
            Sandbox(root, [FileEntry(root / "file", Access.READ)])
        )
        result: RunResult = terminal.run(
            Cat.parse([*(["-n"] if number else []), "file"])
        )

    assert result.program == Path("cat")
    assert result.exit_code == 0
    assert result.stdout == expected
    assert result.stderr == ""


@settings(max_examples=20, deadline=None)
@given(FILES)
def test_run_checks_the_paths_of_a_command(files: list[list[str]]) -> None:
    names: list[str] = [f"file{index}" for index in range(len(files))]

    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        for name, file in zip(names, files):
            (root / name).write_text("".join(f"{line}\n" for line in file))
        terminal: Terminal = Terminal(Sandbox(root, []))

        with pytest.raises(PermissionError):
            terminal.run(Cat.parse(names))
