import functools
import tempfile
from collections.abc import Callable
from pathlib import Path

from hypothesis import assume, given
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, FileEntry, Sandbox, SandboxEntry

NAMES: st.SearchStrategy[str] = st.text(
    st.characters(exclude_characters="/\x00", exclude_categories=["Cs"]), min_size=1
).filter(lambda name: name not in {".", ".."})
ACCESSES: st.SearchStrategy[Access] = st.lists(
    st.sampled_from([Access.READ, Access.WRITE, Access.EXECUTE])
).map(lambda rights: functools.reduce(Access.__or__, rights, Access.NONE))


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
