from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, FileEntry, Sandbox

NAMES: st.SearchStrategy[str] = st.text(
    st.characters(exclude_characters="/\x00", exclude_categories=["Cs"]), min_size=1
).filter(lambda name: name not in {".", ".."})
PATHS: st.SearchStrategy[Path] = st.lists(NAMES, min_size=1).map(
    lambda names: Path(*names)
)
ACCESSES: st.SearchStrategy[Access] = st.builds(Access, st.integers(0, 7))


@given(PATHS)
def test_lookup_without_matching_entry_grants_no_access(path: Path) -> None:
    sandbox: Sandbox = Sandbox(Path("/"))

    assert sandbox[path] == Access.NONE


@given(st.lists(NAMES, min_size=1), st.lists(NAMES, min_size=1), ACCESSES, ACCESSES)
def test_exact_entry_wins_over_ancestor(
    ancestor: list[str], rest: list[str], inherited: Access, exact: Access
) -> None:
    path: Path = Path(*ancestor, *rest)
    sandbox: Sandbox = Sandbox(
        Path("/"),
        [DirectoryEntry(Path(*ancestor), inherited), FileEntry(path, exact)],
    )

    assert sandbox[path] == exact
