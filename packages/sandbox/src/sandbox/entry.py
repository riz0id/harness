import posixpath
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Self, override

from sandbox.access import Access

__all__: list[str] = [
    "DirectoryEntry",
    "FileEntry",
    "SandboxEntry",
    "SymlinkEntry",
]


def normalize_path(path: Path, root: Path) -> Path:
    """
    Resolve *path* against *root*.

    The result is normalized lexically, collapsing ``.``, ``..``, and
    redundant separators without consulting the filesystem, so symlinks are
    not followed. A relative *path* is taken to be relative to *root*, while an
    absolute *path* is used as given. The result may lie outside *root*.

    :param path: The path to resolve, relative to *root* if it is not absolute.
    :type path: ~pathlib.Path
    :param root: The directory that *path* is resolved against.
    :type root: ~pathlib.Path
    :returns: The normalized absolute form of *path*.
    :rtype: ~pathlib.Path
    """

    return Path(posixpath.normpath(root / path))


@dataclass(frozen=True, slots=True)
class SandboxEntry:
    path: Path
    access: Access

    def normalize_entry(self: Self, root: Path) -> Self:
        """
        Rewrite this entry so that the paths it holds are absolute.

        The path of this entry is resolved against *root* and normalized
        lexically, without consulting the filesystem. Fields that hold no path
        are carried over unchanged.

        :param root: The directory that the paths of this entry are resolved
            against.
        :type root: ~pathlib.Path
        :returns: An entry granting the same rights as this entry by absolute
            paths.
        :rtype: ~typing.Self
        """

        return replace(self, path=normalize_path(self.path, root))


@dataclass(frozen=True, slots=True)
class FileEntry(SandboxEntry):
    pass


@dataclass(frozen=True, slots=True)
class DirectoryEntry(SandboxEntry):
    recursive: bool = True


@dataclass(frozen=True, slots=True)
class SymlinkEntry(SandboxEntry):
    """
    A symlink at :attr:`path` that leads to :attr:`target`.

    A sandbox follows a symlink only if it holds an entry of this class for
    it. A symlink joins two paths, so :attr:`access` is granted alike at the
    link and at the location it leads to. :attr:`path` is the location of the
    link itself and must not pass through another symlink.

    :ivar target: The location the symlink leads to, relative to the directory
        holding the symlink if it is not absolute.
    :vartype target: ~pathlib.Path
    """

    target: Path

    @override
    def normalize_entry(self: Self, root: Path) -> Self:
        """
        Rewrite this entry so that the paths it holds are absolute.

        The path of this entry is resolved against *root* and normalized
        lexically, without consulting the filesystem. The target is resolved
        against the directory holding the symlink, as it would be on disk.

        :param root: The directory that the paths of this entry are resolved
            against.
        :type root: ~pathlib.Path
        :returns: An entry granting the same rights as this entry by absolute
            paths.
        :rtype: ~typing.Self
        """

        path: Path = normalize_path(self.path, root)
        target: Path = normalize_path(self.target, path.parent)

        return replace(self, path=path, target=target)
