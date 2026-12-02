import functools
import os
import tempfile
from collections.abc import Callable
from pathlib import Path

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st
from sandbox import (
    Access,
    DirectoryEntry,
    FileEntry,
    Sandbox,
    SandboxEntry,
    SymlinkEntry,
)

type Node = tuple[str, Path, Path, Access]

NAMES: st.SearchStrategy[str] = st.text(
    st.characters(exclude_characters="/\x00", exclude_categories=["Cs"]), min_size=1
).filter(lambda name: name not in {".", ".."})
ACCESSES: st.SearchStrategy[Access] = st.lists(
    st.sampled_from([Access.READ, Access.WRITE, Access.EXECUTE])
).map(lambda rights: functools.reduce(Access.__or__, rights, Access.NONE))
POOL: st.SearchStrategy[str] = st.sampled_from(["a", "b", "c"])
PATHS: st.SearchStrategy[Path] = st.lists(POOL, min_size=1, max_size=3).map(
    lambda names: Path(*names)
)
ENTRIES: st.SearchStrategy[SandboxEntry] = st.one_of(
    st.builds(FileEntry, PATHS, ACCESSES),
    st.builds(DirectoryEntry, PATHS, ACCESSES, st.booleans()),
)
NODES: st.SearchStrategy[list[Node]] = st.lists(
    st.tuples(
        st.sampled_from(["directory", "file", "symlink", "hardlink"]),
        PATHS,
        PATHS,
        ACCESSES,
    )
)


def plant(root: Path, nodes: list[Node]) -> list[SandboxEntry]:
    links: list[SandboxEntry] = []

    for kind, path, other, access in nodes:
        location: Path = root / path
        target: Path = Path(os.path.realpath(root / other))

        if (
            os.path.lexists(location)
            or not location.parent.is_dir()
            or Path(os.path.realpath(location.parent)) != location.parent
        ):
            continue

        match kind:
            case "directory":
                location.mkdir()
            case "file":
                location.write_bytes(b"content")
                location.chmod(0o700)
            case "symlink" if target.exists():
                link: Path = Path(os.path.relpath(root / other, location.parent))
                location.symlink_to(link)
                links.append(SymlinkEntry(location, access, link))
            case "hardlink" if target.is_file():
                os.link(target, location)
            case _:
                pass

    return links


@st.composite
def unrelated_entries(
    draw: st.DrawFn, names: list[str], key: Callable[[Path], tuple[str, ...]]
) -> list[SandboxEntry]:
    depths: st.SearchStrategy[int] = st.integers(0, len(names) - 1)
    ancestors: list[SandboxEntry] = []
    descendants: list[SandboxEntry] = []
    siblings: list[SandboxEntry] = []

    for depth in draw(st.lists(depths)):
        ancestor: Path = Path(*names[:depth])
        ancestors.append(
            draw(
                st.one_of(
                    st.builds(FileEntry, st.just(ancestor), ACCESSES),
                    st.builds(
                        DirectoryEntry, st.just(ancestor), ACCESSES, st.just(False)
                    ),
                )
            )
        )

    for rest in draw(st.lists(st.lists(NAMES, min_size=1))):
        descendant: Path = Path(*names, *rest)
        descendants.append(
            draw(
                st.one_of(
                    st.builds(FileEntry, st.just(descendant), ACCESSES),
                    st.builds(
                        DirectoryEntry, st.just(descendant), ACCESSES, st.booleans()
                    ),
                )
            )
        )

    for depth in draw(st.lists(depths)):
        other: str = draw(NAMES)
        assume(key(Path(other)) != key(Path(names[depth])))
        sibling: Path = Path(*names[:depth], other, *draw(st.lists(NAMES)))
        siblings.append(
            draw(
                st.one_of(
                    st.builds(FileEntry, st.just(sibling), ACCESSES),
                    st.builds(
                        DirectoryEntry, st.just(sibling), ACCESSES, st.booleans()
                    ),
                )
            )
        )

    return draw(st.permutations([*ancestors, *descendants, *siblings]))


@given(st.data())
def test_lookup_without_matching_entry_grants_no_access(data: st.DataObject) -> None:
    names: list[str] = data.draw(st.lists(NAMES, min_size=1))

    with tempfile.TemporaryDirectory() as directory:
        keyed: Sandbox = Sandbox(Path(directory))
        entries: list[SandboxEntry] = data.draw(unrelated_entries(names, keyed.key))
        sandbox: Sandbox = Sandbox(Path(directory), entries)

        assert sandbox[Path(*names)] == Access.NONE


@given(st.lists(NAMES, min_size=1), st.lists(NAMES, min_size=1), ACCESSES, ACCESSES)
def test_exact_entry_wins_over_ancestor(
    ancestor: list[str], rest: list[str], inherited: Access, exact: Access
) -> None:
    path: Path = Path(*ancestor, *rest)

    with tempfile.TemporaryDirectory() as directory:
        sandbox: Sandbox = Sandbox(
            Path(directory),
            [DirectoryEntry(Path(*ancestor), inherited), FileEntry(path, exact)],
        )

        assert sandbox[path] == exact


@st.composite
def entries_at(draw: st.DrawFn, names: list[str], root: Path) -> SandboxEntry:
    parts: list[str] = []

    for name in names:
        for detour in draw(st.lists(NAMES)):
            parts.extend([detour, ".."])
        parts.append(name)

    for detour in draw(st.lists(NAMES)):
        parts.extend([detour, ".."])

    path: Path = draw(st.sampled_from([Path(), root])).joinpath(*parts)

    return draw(
        st.one_of(
            st.builds(FileEntry, st.just(path), ACCESSES),
            st.builds(DirectoryEntry, st.just(path), ACCESSES, st.booleans()),
        )
    )


@given(st.data())
def test_last_entry_for_a_location_wins(data: st.DataObject) -> None:
    names: list[str] = data.draw(st.lists(NAMES, min_size=1))

    with tempfile.TemporaryDirectory() as directory:
        root: Path = Sandbox(Path(directory)).root
        entries: list[SandboxEntry] = data.draw(
            st.lists(entries_at(names, root), min_size=1)
        )
        last: SandboxEntry = data.draw(entries_at(names, root))
        sandbox: Sandbox = Sandbox(root, [*entries, last])

        assert sandbox[last.path] == last.access


@given(st.lists(ENTRIES), PATHS, ACCESSES)
def test_lookup_matches_reference(
    entries: list[SandboxEntry], path: Path, required: Access
) -> None:
    latest: dict[Path, SandboxEntry] = {entry.path: entry for entry in entries}
    expected: Access = Access.NONE

    for depth in range(1, len(path.parts)):
        ancestor: SandboxEntry | None = latest.get(Path(*path.parts[:depth]))

        if isinstance(ancestor, DirectoryEntry) and ancestor.recursive:
            expected: Access = ancestor.access

    exact: SandboxEntry | None = latest.get(path)

    if exact is not None:
        expected: Access = exact.access

    with tempfile.TemporaryDirectory() as directory:
        sandbox: Sandbox = Sandbox(Path(directory), entries)

        assert sandbox[path] == expected
        assert sandbox.allows(path, required) == (required in expected)


@given(NODES, st.booleans(), PATHS)
def test_resolve_agrees_with_realpath(
    nodes: list[Node], declared: bool, path: Path
) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        links: list[SandboxEntry] = plant(root, nodes)
        sandbox: Sandbox = Sandbox(root, links if declared else [])
        real: Path = Path(os.path.realpath(root / path))

        if declared or real == root / path:
            assert sandbox.resolve(path) == real
        else:
            with pytest.raises(PermissionError):
                sandbox.resolve(path)


@given(NODES, st.lists(ENTRIES), PATHS, ACCESSES)
def test_open_follows_policy(
    nodes: list[Node], entries: list[SandboxEntry], path: Path, access: Access
) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        sandbox: Sandbox = Sandbox(root, [*entries, *plant(root, nodes)])
        real: Path = Path(os.path.realpath(root / path))
        openable: bool = (
            access != Access.NONE
            and access in sandbox[real]
            and real.is_file()
            and os.stat(real).st_nlink == 1
        )

        if openable:
            with sandbox.open(path, access) as descriptor:
                assert os.path.samestat(os.fstat(descriptor), os.stat(real))
                assert descriptor in sandbox.descriptors
        else:
            with (
                pytest.raises((PermissionError, FileNotFoundError)),
                sandbox.open(path, access),
            ):
                pass

        assert sandbox.descriptors == set()


@given(NODES, st.lists(ENTRIES), PATHS)
def test_create_follows_policy(
    nodes: list[Node], entries: list[SandboxEntry], path: Path
) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root: Path = Path(os.path.realpath(directory))
        sandbox: Sandbox = Sandbox(root, [*entries, *plant(root, nodes)])
        real: Path = Path(os.path.realpath(root / path))
        replaceable: bool = real.is_file() and os.stat(real).st_nlink == 1
        vacant: bool = not os.path.lexists(real) and real.parent.is_dir()
        creatable: bool = Access.WRITE in sandbox[real] and (replaceable or vacant)

        if creatable:
            with sandbox.create(path) as descriptor:
                assert os.fstat(descriptor).st_size == 0

            assert real.read_bytes() == b""
        else:
            with (
                pytest.raises((PermissionError, FileNotFoundError)),
                sandbox.create(path),
            ):
                pass

        assert sandbox.descriptors == set()
