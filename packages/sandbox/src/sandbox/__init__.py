import os
import posixpath
import stat
from collections.abc import Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Self

import pygtrie

from sandbox.access import Access
from sandbox.entry import (
    DirectoryEntry,
    FileEntry,
    SandboxEntry,
    SymlinkEntry,
)
from sandbox.spec import Denied, FileNotFound, NotAFile

__all__: list[str] = [
    "Access",
    "DirectoryEntry",
    "EntryTrie",
    "FileEntry",
    "Sandbox",
    "SandboxEntry",
    "SymlinkEntry",
]

type EntryTrie = pygtrie.Trie[tuple[str, ...], SandboxEntry, str]


def normalize_path(path: Path, root: Path) -> Path:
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
    :type path: ~pathlib.Path
    :param root: The directory that *path* is resolved against and confined to.
    :type root: ~pathlib.Path
    :returns: The normalized absolute form of *path*.
    :rtype: ~pathlib.Path
    :raises Denied: If *path* escapes *root*.
    """

    base: Path = Path(posixpath.normpath(root))
    resolved: Path = Path(posixpath.normpath(base / path))

    if resolved.is_relative_to(base):
        return resolved
    else:
        raise Denied(path=path)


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
    :raises Denied: If a path of *entry* escapes *root*.
    """

    path: Path = normalize_path(entry.path, root)

    if isinstance(entry, SymlinkEntry):
        target: Path = normalize_path(path.parent / entry.target, root)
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
        :raises Denied: If a path of an entry escapes *root*.
        """

        self.root: Path = root
        self.entries: EntryTrie = pygtrie.Trie(
            (normalized.path.parts, normalized)
            for normalized in (normalize_entry(entry, root) for entry in entries)
        )

    def __getitem__(self: Self, path: Path) -> Access:
        """
        Return the access rights this sandbox grants for *path*.

        The entry whose path is exactly *path* decides the result if one
        exists. Otherwise the rights are inherited from the deepest ancestor of
        *path* that has a recursive :class:`~sandbox.entry.DirectoryEntry`, and
        :attr:`Access.NONE <sandbox.access.Access.NONE>` if there
        is no such ancestor.

        :param path: The path to resolve, relative to :attr:`root` if it is not absolute.
        :type path: ~pathlib.Path
        :returns: The rights granted for *path*.
        :rtype: ~sandbox.access.Access
        :raises Denied: If *path* escapes :attr:`root`.
        """

        key: tuple[str, ...] = normalize_path(path, self.root).parts
        access: Access = Access.NONE

        for step in self.entries.prefixes(key):
            entry: SandboxEntry = step.value

            if step.key == key:
                return entry.access

            if isinstance(entry, DirectoryEntry) and entry.recursive:
                access = entry.access

        return access

    def allows(self: Self, path: Path, access: Access) -> bool:
        """
        Check that this sandbox grants every right in *access* for *path*.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to check for. Compound flags are satisfied
            only if all of their constituent rights are granted, and
            :attr:`Access.NONE <sandbox.access.Access.NONE>` is
            always satisfied.
        :type access: ~sandbox.access.Access
        :returns: :data:`True` if *path* is granted all rights in *access*.
        :rtype: bool
        :raises Denied: If *path* escapes :attr:`root`.
        """

        return access in self[path]

    def check(self: Self, path: Path, access: Access) -> None:
        """
        Require that this sandbox grants every right in *access* for *path*.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.access.Access
        :raises Denied: If *path* escapes :attr:`root`, or is not granted all
            rights in *access*.
        """

        if not self.allows(path, access):
            raise Denied(path=path)

    def check_file(self: Self, path: Path, access: Access) -> Path:
        """
        Require that *path* names an existing regular file that this sandbox
        grants every right in *access* for.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.access.Access
        :returns: The normalized absolute form of *path*.
        :rtype: ~pathlib.Path
        :raises Denied: If *path* escapes :attr:`root`, is not granted all
            rights in *access*, or the operating system denies access to it.
        :raises FileNotFound: If no file exists at *path*.
        :raises NotAFile: If *path* names a directory or another non-file entry.
        """

        resolved: Path = normalize_path(path, self.root)
        self.check(resolved, access)

        try:
            status: os.stat_result = resolved.stat()
        except PermissionError:
            raise Denied(path=resolved)
        except (FileNotFoundError, NotADirectoryError):
            raise FileNotFound(path=resolved)

        if not stat.S_ISREG(status.st_mode):
            raise NotAFile(path=resolved)

        return resolved
