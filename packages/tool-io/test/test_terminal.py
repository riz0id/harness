from pathlib import Path

import pytest
from sandbox import Access, DirectoryEntry, Sandbox
from shell_lang import ParseError
from shell_lang.forms import Script, Simple, SingleQuoted

import tool_io.tools.terminal as terminal_module
from tool_io.spec.run import RunInput
from tool_io.tools.terminal import Terminal


def make_terminal(root: Path) -> Terminal:
    return Terminal(Sandbox(root, [DirectoryEntry(root, Access.EXECUTE)]))


def make_program(root: Path, body: str) -> Path:
    program: Path = root / "program.sh"
    program.write_text(f"#!/bin/sh\n{body}\n")
    program.chmod(0o755)
    return program


def test_run_output_is_unchanged(tmp_path: Path) -> None:
    program: Path = make_program(tmp_path, 'printf "%s\\n" "$@"')
    result = make_terminal(tmp_path).run(
        RunInput(program=program, args=["a b", "$HOME"])
    )
    assert result.exit_code == 0
    assert result.stdout == "a b\n$HOME\n"


def test_parsed_arguments_keep_dollar_literal(tmp_path: Path) -> None:
    program: Path = make_program(tmp_path, "true")
    terminal: Terminal = make_terminal(tmp_path)
    terminal.run(RunInput(program=program, args=["$HOME"]))
    assert isinstance(terminal.parsed, Script)
    command = terminal.parsed.statements[0].pipelines[0].commands[0]
    assert isinstance(command, Simple)
    assert isinstance(command.args[0], SingleQuoted)
    assert command.args[0].text == "$HOME"


def test_parse_error_stops_the_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    program: Path = make_program(tmp_path, 'touch "$0.ran"')

    def refuse(text: str) -> Script:
        raise ParseError("refused", 0)

    monkeypatch.setattr(terminal_module, "expand", refuse)
    with pytest.raises(ParseError):
        make_terminal(tmp_path).run(RunInput(program=program, args=[]))
    assert not (tmp_path / "program.sh.ran").exists()


def test_missing_program_fails_before_parsing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(text: str) -> Script:
        raise AssertionError("parsed")

    monkeypatch.setattr(terminal_module, "expand", fail)
    with pytest.raises(FileNotFoundError):
        make_terminal(tmp_path).run(RunInput(program=tmp_path / "missing", args=[]))
