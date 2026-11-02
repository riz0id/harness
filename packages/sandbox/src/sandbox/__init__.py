import posixpath
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Self

import pygtrie

from sandbox.access import Access
from sandbox.entry import (
    DirectoryEntry,
    Entry,
    FileEntry,
    SandboxEntry,
    SymlinkEntry,
)
from sandbox.errors import SandboxError

__all__: list[str] = [
    "Access",
    "DirectoryEntry",
    "Entry",
    "EntryTrie",
    "FileEntry",
    "Sandbox",
    "SandboxEntry",
    "SandboxError",
    "SymlinkEntry",
]

type EntryTrie = pygtrie.Trie[tuple[str, ...], SandboxEntry, str]


def normalize_path(path: PurePosixPath, root: Path) -> PurePosixPath:
    base: PurePosixPath = PurePosixPath(posixpath.normpath(root))
    resolved: PurePosixPath = PurePosixPath(posixpath.normpath(base / path))

    if resolved.is_relative_to(base):
        return resolved.relative_to(base)
    else:
        raise SandboxError(root, path)


@dataclass(frozen=False, init=False, slots=True)
class Sandbox:
    root: Path
    entries: EntryTrie

    def __init__(self: Self, root: Path, entries: Iterable[SandboxEntry] = ()) -> None:
        self.root: Path = root
        self.entries: EntryTrie = pygtrie.Trie(
            (normalize_path(entry.path, root).parts, entry) for entry in entries
        )

    def resolve(self: Self, path: PurePosixPath) -> Path:
        return self.root / normalize_path(path, self.root)

    def access_for(self: Self, path: PurePosixPath) -> Access:
        key: tuple[str, ...] = normalize_path(path, self.root).parts
        exact: SandboxEntry | None = self.entries.get(key)

        if exact is not None:
            return exact.access

        access: Access = Access.NONE

        for depth in range(len(key)):
            entry: SandboxEntry | None = self.entries.get(key[:depth])

            if isinstance(entry, DirectoryEntry) and entry.recursive:
                access = entry.access

        return access

    def allows(self: Self, path: PurePosixPath, access: Access) -> bool:
        return access in self.access_for(path)
