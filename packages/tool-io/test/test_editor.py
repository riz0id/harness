import io
import re
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from hypothesis import given
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, FileEntry, Sandbox, SandboxEntry
from tool_io.spec.errors import OutOfRangeError
from tool_io.spec.tools.editor.read import ReadInput, ReadResult
from tool_io.spec.tools.editor.search import (
    InvalidPatternError,
    SearchInput,
    SearchResult,
)
from tool_io.spec.tools.editor.update import (
    EmptyOldString,
    NoChange,
    UpdateInput,
    UpdateResult,
)
from tool_io.spec.tools.editor.write import (
    NotADirectory,
    PathTakenError,
    WriteInput,
    WriteResult,
)
from tool_io.tools import editor as implementation
from tool_io.tools.editor import Editor

FILES: list[str] = ["a.txt", "b.txt", "c.txt"]
PATTERNS: list[str] = ["a", "b+", "a*", "^a", "b$", "[ab]{2}", "(", "\\"]
TEXTS: st.SearchStrategy[str] = st.text("ab\n\ré", max_size=30)
PATHS: st.SearchStrategy[Path] = st.lists(
    st.sampled_from(["a", "b", "c"]), min_size=1, max_size=3
).map(lambda names: Path(*names))


def open_editor(directory: str, *entries: SandboxEntry) -> Editor:
    return Editor(
        Sandbox(Path(directory), [DirectoryEntry(Path(), Access.WRITE), *entries])
    )


def location(offset: int) -> dict[str, object]:
    return {"line": 1, "column": 0, "offset": offset}


def lines_of(text: str) -> list[str]:
    return [
        raw.decode("utf-8").removesuffix("\n").removesuffix("\r")
        for raw in io.BytesIO(text.encode("utf-8"))
    ]


@given(TEXTS, st.integers(0, 40), st.integers(0, 40), st.integers(1, 8))
def test_read_returns_the_requested_slice(
    text: str, offset: int, limit: int, cap: int
) -> None:
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_CHARACTERS", cap),
    ):
        editor: Editor = open_editor(directory)
        file: Path = editor.sandbox.root / "file"
        file.write_bytes(text.encode("utf-8"))
        data: dict[str, object] = {"path": "file", "offset": offset, "limit": limit}
        arguments: ReadInput = ReadInput.parse(data)

        if offset > len(text):
            with pytest.raises(OutOfRangeError) as raised:
                editor.read(arguments)

            assert raised.value.offset == offset
            assert raised.value.file_size == len(text)
        else:
            budget: int = cap if limit == 0 else min(limit, cap)
            before: str = text[:offset]
            result: ReadResult = editor.read(arguments)

            assert result.path == file
            assert result.content == text[offset : offset + budget]
            assert result.span.start.offset == offset
            assert result.span.start.line == 1 + before.count("\n")
            assert result.span.start.column == len(before.rpartition("\n")[2])
            assert result.span.end.offset == offset + len(result.content)
            assert result.truncated == (budget != limit and offset + budget < len(text))


@given(
    st.text("ab\n", max_size=12),
    st.text("ab\n", max_size=2),
    st.text("ab\n", max_size=2),
    st.none() | st.tuples(st.integers(0, 14), st.integers(0, 14)),
)
def test_update_replaces_within_the_span(
    text: str, old: str, new: str, bounds: tuple[int, int] | None
) -> None:
    start: int = 0 if bounds is None else min(bounds)
    end: int = len(text) if bounds is None else max(bounds)
    span: dict[str, object] = (
        {}
        if bounds is None
        else {"span": {"start": location(start), "end": location(end)}}
    )
    data: dict[str, object] = {
        "path": "file",
        "old_string": old,
        "new_string": new,
        **span,
    }

    with tempfile.TemporaryDirectory() as directory:
        editor: Editor = open_editor(directory)
        file: Path = editor.sandbox.root / "file"
        file.write_bytes(text.encode("utf-8"))
        arguments: UpdateInput = UpdateInput.parse(data)
        expected: str = text

        if old == "":
            with pytest.raises(EmptyOldString):
                editor.update(arguments)
        elif old == new:
            with pytest.raises(NoChange):
                editor.update(arguments)
        elif end > len(text):
            with pytest.raises(OutOfRangeError):
                editor.update(arguments)
        else:
            result: UpdateResult = editor.update(arguments)
            expected: str = (
                text[:start] + text[start:end].replace(old, new) + text[end:]
            )

            assert result.replacements == text[start:end].count(old)

        assert file.read_bytes() == expected.encode("utf-8")


@given(st.lists(st.tuples(st.booleans(), PATHS)), PATHS, TEXTS)
def test_write_creates_the_file_or_names_what_blocks_it(
    existing: list[tuple[bool, Path]], path: Path, content: str
) -> None:
    with tempfile.TemporaryDirectory() as directory:
        editor: Editor = open_editor(directory)
        root: Path = editor.sandbox.root

        for is_directory, other in existing:
            taken: Path = root / other

            if taken.exists() or any(parent.is_file() for parent in taken.parents):
                continue

            if is_directory:
                taken.mkdir(parents=True)
            else:
                taken.parent.mkdir(parents=True, exist_ok=True)
                taken.write_bytes(b"old")

        target: Path = root / path
        blocking: Path | None = next(
            (parent for parent in reversed(target.parents) if parent.is_file()), None
        )
        data: dict[str, object] = {"path": str(path), "content": content}
        arguments: WriteInput = WriteInput.parse(data)

        if target.is_dir():
            with pytest.raises(PathTakenError) as taken_error:
                editor.write(arguments)

            assert taken_error.value.path == target
        elif blocking is not None:
            with pytest.raises(NotADirectory) as blocked:
                editor.write(arguments)

            assert blocked.value.path == blocking
        else:
            result: WriteResult = editor.write(arguments)
            reread: dict[str, object] = {"path": str(path)}

            assert result.path == target
            assert target.read_bytes() == content.encode("utf-8")
            assert editor.read(ReadInput.parse(reread)).content == content


@given(
    st.dictionaries(st.sampled_from(FILES), st.text("abA\n\r", max_size=20)),
    st.sets(st.sampled_from(FILES)),
    st.sampled_from(PATTERNS),
    st.booleans(),
    st.integers(0, 5),
)
def test_search_reports_every_match_in_granted_files(
    files: dict[str, str],
    hidden: set[str],
    pattern: str,
    case_sensitive: bool,
    limit: int,
) -> None:
    data: dict[str, object] = {
        "glob": "*.txt",
        "pattern": pattern,
        "case_sensitive": case_sensitive,
        "limit": limit,
    }

    with tempfile.TemporaryDirectory() as directory:
        editor: Editor = open_editor(
            directory, *(FileEntry(Path(name), Access.NONE) for name in hidden)
        )
        root: Path = editor.sandbox.root
        arguments: SearchInput = SearchInput.parse(data)

        for name, text in files.items():
            (root / name).write_bytes(text.encode("utf-8"))

        try:
            regex: re.Pattern[str] | None = re.compile(
                pattern, re.NOFLAG if case_sensitive else re.IGNORECASE
            )
        except re.error:
            regex: re.Pattern[str] | None = None

        if regex is None:
            with pytest.raises(InvalidPatternError):
                editor.search(arguments)
        else:
            expected: list[tuple[Path, int, int, str]] = [
                (root / name, index + 1, hit.start(), hit.group())
                for name in sorted(files)
                if name not in hidden
                for index, line in enumerate(lines_of(files[name]))
                for hit in regex.finditer(line)
            ]
            result: SearchResult = editor.search(arguments)

            assert [
                (found.path, found.location.line, found.location.column, found.text)
                for found in result.matches
            ] == (expected if limit == 0 else expected[:limit])
            assert result.truncated == (limit != 0 and len(expected) > limit)
            assert result.denied == sorted(
                root / name for name in hidden if name in files
            )

            for found in result.matches:
                offset: int = found.location.offset
                source: str = files[found.path.name]

                assert source[offset : offset + len(found.text)] == found.text


@given(st.integers(1, 8), st.integers(1, 30))
def test_search_without_a_limit_stops_at_max_matches(cap: int, extra: int) -> None:
    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_MATCHES", cap),
    ):
        editor: Editor = open_editor(directory)
        (editor.sandbox.root / "a.txt").write_text("a\n" * (cap + extra))
        arguments: SearchInput = SearchInput.parse(
            {"glob": "*.txt", "pattern": "a", "case_sensitive": True, "limit": 0}
        )
        result: SearchResult = editor.search(arguments)

    assert [found.location.line for found in result.matches] == list(range(1, cap + 1))
    assert result.truncated is True


@given(st.data())
def test_search_with_a_limit_below_max_matches_stops_at_the_limit(
    data: st.DataObject,
) -> None:
    cap: int = data.draw(st.integers(2, 8))
    limit: int = data.draw(st.integers(1, cap - 1))
    count: int = data.draw(st.integers(limit + 1, 3 * cap))

    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_MATCHES", cap),
    ):
        editor: Editor = open_editor(directory)
        (editor.sandbox.root / "a.txt").write_text("a\n" * count)
        arguments: SearchInput = SearchInput.parse(
            {"glob": "*.txt", "pattern": "a", "case_sensitive": True, "limit": limit}
        )
        result: SearchResult = editor.search(arguments)

    assert [found.location.line for found in result.matches] == list(
        range(1, limit + 1)
    )
    assert result.truncated is True


@given(st.data())
def test_search_at_or_under_max_matches_returns_every_match(
    data: st.DataObject,
) -> None:
    cap: int = data.draw(st.integers(1, 8))
    count: int = data.draw(st.integers(0, cap))

    with (
        tempfile.TemporaryDirectory() as directory,
        patch.object(implementation, "MAX_MATCHES", cap),
    ):
        editor: Editor = open_editor(directory)
        (editor.sandbox.root / "a.txt").write_text("a\n" * count)
        arguments: SearchInput = SearchInput.parse(
            {"glob": "*.txt", "pattern": "a", "case_sensitive": True, "limit": 0}
        )
        result: SearchResult = editor.search(arguments)

    assert [found.location.line for found in result.matches] == list(
        range(1, count + 1)
    )
    assert result.truncated is False
