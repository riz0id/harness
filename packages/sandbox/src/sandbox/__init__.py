import posixpath
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from typing import Self, cast

import pygtrie

from sandbox.access import Access
from sandbox.entry import (
    DirectoryEntry,
    FileEntry,
    SandboxEntry,
    SymlinkEntry,
)
from sandbox.errors import SandboxError

__all__: list[str] = [
    "Access",
    "DirectoryEntry",
    "EntryTrie",
    "FileEntry",
    "Sandbox",
    "SandboxEntry",
    "SandboxError",
    "SymlinkEntry",
]

type EntryTrie = pygtrie.Trie[tuple[str, ...], SandboxEntry, str]

type EntryStep = pygtrie._Step[tuple[str, ...], SandboxEntry, str]


def normalize_path(path: PurePosixPath, root: Path) -> PurePosixPath:
    """
    Resolve *path* against *root* and confine it to *root*.

    Both paths are normalized lexically, collapsing ``.``, ``..``, and
    redundant separators without consulting the filesystem, so symlinks are
    not followed. A relative *path* is taken to be relative to *root*, while an
    absolute *path* is used as given.

    Because ``..`` components are collapsed before *path* is checked against
    *root*, a path that climbs out of *root* is rejected rather than clamped to
    it, even if it would climb back in afterwards.

    :param path: The path to resolve, relative to *root* if it is not absolute.
    :type path: ~pathlib.PurePosixPath
    :param root: The directory that *path* is resolved against and confined to.
    :type root: ~pathlib.Path
    :returns: The normalized absolute form of *path*.
    :rtype: ~pathlib.PurePosixPath
    :raises SandboxError: If *path* escapes *root*.
    """

    base: PurePosixPath = PurePosixPath(posixpath.normpath(root))
    resolved: PurePosixPath = PurePosixPath(posixpath.normpath(base / path))

    if resolved.is_relative_to(base):
        return resolved
    else:
        raise SandboxError(root, path)


def normalize_entry(entry: SandboxEntry, root: Path) -> SandboxEntry:
    """
    Rewrite *entry* so that the paths it holds are absolute.

    The path of *entry* is resolved by :func:`normalize_path`. The target of a
    :class:`~sandbox.entry.SymlinkEntry` is resolved against the directory
    holding the symlink, as it would be on disk, and is confined to *root* as
    well. Fields that hold no path are carried over unchanged.

    :param entry: The entry to rewrite.
    :type entry: ~sandbox.entry.SandboxEntry
    :param root: The directory that the paths of *entry* are resolved against
        and confined to.
    :type root: ~pathlib.Path
    :returns: An entry granting the same rights as *entry* by absolute paths.
    :rtype: ~sandbox.entry.SandboxEntry
    :raises SandboxError: If a path of *entry* escapes *root*.
    """

    path: PurePosixPath = normalize_path(entry.path, root)

    if isinstance(entry, SymlinkEntry):
        target: PurePosixPath = normalize_path(path.parent / entry.target, root)
        return replace(entry, path=path, target=target)

    return replace(entry, path=path)


@dataclass(frozen=False, init=False, slots=True)
class Sandbox:
    """
    An access-control policy for the filesystem subtree rooted at *root*.

    A sandbox maps paths to the :class:`~sandbox.access.Access` rights granted
    for them. Rights are described by :class:`~sandbox.entry.SandboxEntry`
    values held in a trie keyed by the absolute path components of each entry.
    Lookups resolve a path against the entries along its prefix chain, so a
    :class:`~sandbox.entry.DirectoryEntry` can grant rights to paths that have
    no entry of their own.

    Every path handed to a sandbox is normalized against *root* and must stay
    within it; paths that escape the root are rejected rather than clamped. The
    entries held by a sandbox carry absolute paths, whichever form the paths
    they were built from took.

    :ivar root: The directory that paths are resolved against and confined to.
    :vartype root: ~pathlib.Path
    :ivar entries: The entries of this sandbox, keyed by the absolute path
        components of each entry.
    :vartype entries: EntryTrie
    """

    root: Path
    entries: EntryTrie

    def __init__(self: Self, root: Path, entries: Iterable[SandboxEntry] = ()) -> None:
        """
        Construct a sandbox confined to *root* granting rights by *entries*.

        :param root: The directory that paths are resolved against and confined
            to.
        :type root: ~pathlib.Path
        :param entries: The entries describing the rights granted by this
            sandbox. The paths of each entry are resolved to absolute form, and
            entries whose paths normalize to the same location are collapsed,
            with the last such entry taking precedence.
        :type entries: ~collections.abc.Iterable[SandboxEntry]
        :raises SandboxError: If a path of an entry escapes *root*.
        """

        self.root: Path = root
        self.entries: EntryTrie = pygtrie.Trie(
            (normalized.path.parts, normalized)
            for normalized in (normalize_entry(entry, root) for entry in entries)
        )

    def __getitem__(self: Self, path: PurePosixPath) -> Access:
        """
        Return the access rights this sandbox grants for *path*.

        The entry whose path is exactly *path* decides the result if one
        exists. Otherwise the rights are inherited from the deepest ancestor of
        *path* that has a recursive :class:`~sandbox.entry.DirectoryEntry`, and
        :attr:`Access.UNSPECIFIED <sandbox.access.Access.UNSPECIFIED>` if there
        is no such ancestor.

        :param path: The path to resolve, relative to :attr:`root` if it is not absolute.
        :type path: ~pathlib.PurePosixPath
        :returns: The rights granted for *path*.
        :rtype: ~sandbox.access.Access
        :raises SandboxError: If *path* escapes :attr:`root`.
        """

        key: tuple[str, ...] = normalize_path(path, self.root).parts
        access: Access = Access.UNSPECIFIED

        for step in cast(Iterator[EntryStep], self.entries.prefixes(key)):
            entry: SandboxEntry = step.value

            if step.key == key:
                return entry.access

            if isinstance(entry, DirectoryEntry) and entry.recursive:
                access = entry.access

        return access

    def allows(self: Self, path: PurePosixPath, access: Access) -> bool:
        """
        Check that this sandbox grants every right in *access* for *path*.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.PurePosixPath
        :param access: The rights to check for. Compound flags are satisfied
            only if all of their constituent rights are granted, and
            :attr:`Access.UNSPECIFIED <sandbox.access.Access.UNSPECIFIED>` is
            always satisfied.
        :type access: ~sandbox.access.Access
        :returns: :data:`True` if *path* is granted all rights in *access*.
        :rtype: bool
        :raises SandboxError: If *path* escapes :attr:`root`.
        """

        return access in self[path]
