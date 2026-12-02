import os
import sys
import tempfile
from pathlib import Path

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
