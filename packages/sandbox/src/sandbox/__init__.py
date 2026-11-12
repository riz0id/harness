import ctypes
import errno
import os
import posixpath
import stat
import sys
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass
from glob import iglob
from pathlib import Path, PurePosixPath
from typing import Self, overload

import pygtrie

from sandbox.access import Access, access_code
from sandbox.entry import (
    DirectoryEntry,
    FileEntry,
    SandboxEntry,
    SymlinkEntry,
)
from sandbox.glob import Glob
from sandbox.spec import Denied, FileNotFound, NotAFile

__all__: list[str] = [
    "Access",
    "DirectoryEntry",
    "EntryTrie",
    "FileEntry",
    "Glob",
    "Sandbox",
    "SandboxEntry",
    "SymlinkEntry",
]

type EntryTrie = pygtrie.Trie[tuple[str, ...], SandboxEntry, str]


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


def resolve_path(path: Path, root: Path = Path("/")) -> Path:
    """
    Resolve *path* against *root* through its symlinks.

    *path* is joined onto *root* and then resolved on the filesystem,
    following every symlink it passes through, including a final symlink whose
    target does not exist, so a ``..`` component is resolved against the
    directory the components before it lead to. The result holds no symlinks,
    including any that *root* is reached through, and may lie outside *root*.

    :param path: The path to resolve, relative to *root* if it is not absolute.
    :type path: ~pathlib.Path
    :param root: The directory that *path* is resolved against.
    :type root: ~pathlib.Path
    :returns: The absolute path that *path* leads to.
    :rtype: ~pathlib.Path
    :raises FileNotFound: If the symlinks of *path* form a cycle.
    """

    try:
        return Path(os.path.realpath(root / path, strict=os.path.ALLOW_MISSING))
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise FileNotFound(path=path)
        else:
            raise


class OpenHow(ctypes.Structure):
    """
    The ``open_how`` argument of the Linux ``openat2`` system call.
    """

    _fields_ = [
        ("flags", ctypes.c_uint64),
        ("mode", ctypes.c_uint64),
        ("resolve", ctypes.c_uint64),
    ]


SYS_OPENAT2: int = 437
RESOLVE_NO_SYMLINKS: int = 0x04
AT_FDCWD: int = -100
PC_CASE_SENSITIVE: int = 11


def open_without_symlinks(path: Path, flags: int) -> int:
    """
    Open *path* with *flags*, failing with :data:`errno.ELOOP` if any component
    of *path* is a symbolic link.

    :param path: The path to open.
    :type path: ~pathlib.Path
    :param flags: The flags to open *path* with.
    :type flags: int
    :returns: The descriptor of the opened file.
    :rtype: int
    :raises OSError: If the open fails.
    """

    if sys.platform == "darwin":
        return os.open(path, flags | os.O_NOFOLLOW_ANY)

    if flags & os.O_PATH:
        flags: int = flags & (os.O_PATH | os.O_CLOEXEC | os.O_DIRECTORY | os.O_NOFOLLOW)

    libc: ctypes.CDLL = ctypes.CDLL(None, use_errno=True)
    how: OpenHow = OpenHow(flags=flags, mode=0, resolve=RESOLVE_NO_SYMLINKS)
    descriptor: int = libc.syscall(
        SYS_OPENAT2, AT_FDCWD, os.fsencode(path), ctypes.byref(how), ctypes.sizeof(how)
    )

    if descriptor == -1:
        code: int = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(path))

    return descriptor


@dataclass(frozen=False, init=False, slots=True)
class Sandbox:
    """
    An access-control policy for filesystem paths resolved against *root*.

    A sandbox maps paths to the :class:`~sandbox.access.Access` rights granted
    for them. Rights are described by :class:`~sandbox.entry.SandboxEntry`
    values held in a trie keyed by the absolute path components of each entry.
    Lookups resolve a path against the entries along its prefix chain, so a
    :class:`~sandbox.entry.DirectoryEntry` can grant rights to paths that have
    no entry of their own.

    Every path handed to a sandbox is normalized against *root*. A path outside
    *root* is not rejected for lying outside it: like any other path, it is
    granted the rights of the entries along its prefix chain. The entries held
    by a sandbox carry absolute paths, whichever form the paths they were built
    from took.

    :ivar root: The directory that paths are resolved against, resolved through
        its symlinks when the sandbox was constructed.
    :vartype root: ~pathlib.Path
    :ivar entries: The entries of this sandbox, keyed by the absolute path
        components of each entry.
    :vartype entries: EntryTrie
    :ivar casefold: Whether the keys of :attr:`entries` are folded by
        :meth:`key` because the volume holding :attr:`root` is
        case-insensitive.
    :vartype casefold: bool
    """

    root: Path
    entries: EntryTrie
    casefold: bool

    def __init__(self: Self, root: Path, entries: Iterable[SandboxEntry] = ()) -> None:
        """
        Construct a sandbox resolving paths against *root* and granting rights
        by *entries*.

        :param root: The directory that paths are resolved against. It is
            resolved through its symlinks once, here.
        :type root: ~pathlib.Path
        :param entries: The entries describing the rights granted by this
            sandbox. The paths of each entry are resolved to absolute form, and
            entries whose paths normalize to the same location are collapsed,
            with the last such entry taking precedence. If the volume holding
            *root* is case-insensitive, entries are keyed by their paths folded
            by :meth:`key`.
        :type entries: ~collections.abc.Iterable[SandboxEntry]
        """

        self.root: Path = Path(os.path.realpath(root))
        self.casefold: bool = (
            sys.platform == "darwin" and os.pathconf(self.root, PC_CASE_SENSITIVE) == 0
        )
        self.entries: EntryTrie = pygtrie.Trie(
            (self.key(normalized.path), normalized)
            for normalized in (entry.normalize_entry(self.root) for entry in entries)
        )

    def key(self: Self, path: Path) -> tuple[str, ...]:
        """
        Return the key that :attr:`entries` holds the entry for *path* under.

        If :attr:`casefold` is set, every component of *path* is folded to its
        case-folded Unicode NFD form, so that names a case- and
        normalization-insensitive volume treats as the same compare equal.

        :param path: The normalized absolute path to key.
        :type path: ~pathlib.Path
        :returns: The components of *path*, folded if :attr:`casefold` is set.
        :rtype: tuple[str, ...]
        """

        if self.casefold:
            return tuple(
                unicodedata.normalize(
                    "NFD", unicodedata.normalize("NFD", part).casefold()
                )
                for part in path.parts
            )
        else:
            return path.parts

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
        """

        key: tuple[str, ...] = self.key(normalize_path(path, self.root))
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
        """

        return access in self[path]

    def check(self: Self, path: Path, access: Access) -> Path:
        """
        Require that this sandbox grants every right in *access* for the path
        *path* leads to.

        *path* is resolved through its symlinks by :func:`resolve_path`, so the
        rights checked are those of the path that reading or writing *path*
        would reach.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.access.Access
        :returns: The absolute path that *path* leads to.
        :rtype: ~pathlib.Path
        :raises Denied: If the path *path* leads to is not granted all rights
            in *access*.
        :raises FileNotFound: If the symlinks of *path* form a cycle.
        """

        resolved: Path = resolve_path(path, self.root)

        if not self.allows(resolved, access):
            raise Denied(paths=[path])

        return resolved

    @overload
    def check_file(self: Self, path: Path, access: Access) -> Path: ...

    @overload
    def check_file(self: Self, path: Glob, access: Access) -> Glob: ...

    def check_file(self: Self, path: Path | Glob, access: Access) -> Path | Glob:
        """
        Require that *path* names an existing regular file that this sandbox
        grants every right in *access* for, or, if *path* is a glob, that it does
        not escape :attr:`root`.

        A path that is not a glob is resolved through its symlinks by
        :meth:`check`, so the file checked is the one *path* leads to.

        :param path: The path or glob to resolve, relative to :attr:`root` if it
            is not absolute.
        :type path: ~pathlib.Path | ~sandbox.glob.Glob
        :param access: The rights to require.
        :type access: ~sandbox.access.Access
        :returns: The absolute path that *path* leads to, or, if *path* is a
            glob, its normalized pattern relative to :attr:`root`.
        :rtype: ~pathlib.Path | ~sandbox.glob.Glob
        :raises Denied: If *path* is a glob that escapes :attr:`root`, or *path*
            is not a glob and the path it leads to is not granted all rights in
            *access*, or the operating system denies access to it. A glob
            escapes :attr:`root` if it is absolute and does not lie under
            :attr:`root`, or begins with ``..``.
        :raises FileNotFound: If *path* is not a glob and no file exists at it.
        :raises NotAFile: If *path* is not a glob and names a directory or
            another non-file entry.
        """

        match path:
            case Path():
                resolved: Path = self.check(path, access)

                try:
                    status: os.stat_result = resolved.stat()
                except PermissionError:
                    raise Denied(paths=[resolved])
                except FileNotFoundError, NotADirectoryError:
                    raise FileNotFound(path=resolved)

                if not stat.S_ISREG(status.st_mode):
                    raise NotAFile(path=resolved)

                return resolved
            case Glob(pattern):
                relative: PurePosixPath = PurePosixPath(posixpath.normpath(pattern))

                if relative.is_absolute():
                    try:
                        relative: PurePosixPath = relative.relative_to(self.root)
                    except ValueError:
                        raise Denied(paths=[Path(pattern)])

                if relative.parts[:1] == ("..",):
                    raise Denied(paths=[Path(pattern)])

                return Glob(str(relative))

    def open(self: Self, filepath: Path, access: Access) -> int:
        """
        Open the regular file *filepath* leads to with the rights in *access*,
        if this sandbox grants every one of them for it.

        *filepath* is resolved through its symlinks and checked by
        :meth:`check_file`, and the path it leads to is opened without following any
        symlink, so the file opened is the one checked. The descriptor is open
        for reading if *access* includes
        :attr:`Access.READ <sandbox.access.Access.READ>`, for writing if it
        includes :attr:`Access.WRITE <sandbox.access.Access.WRITE>`, and for
        execution only otherwise.

        :param filepath: The path to open, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :param access: The rights to open *filepath* with.
        :type access: ~sandbox.access.Access
        :returns: The descriptor of the opened file, owned by the caller.
        :rtype: int
        :raises Denied: If *access* is
            :attr:`Access.NONE <sandbox.access.Access.NONE>`, the path
            *filepath* leads to is not granted every right in *access*, a
            component of that path changes to a symbolic link
            after the check, the file has more than one hard link, or the
            operating system denies access to it.
        :raises FileNotFound: If no file exists at *filepath*, or the symlinks
            of *filepath* form a cycle.
        :raises NotAFile: If *filepath* names a directory, a FIFO, a socket, or
            another non-file entry.
        """

        mode: int | None = access_code(access)

        if mode is None:
            raise Denied(paths=[filepath])

        resolved: Path = self.check_file(filepath, access)

        try:
            descriptor: int = open_without_symlinks(
                resolved, mode | os.O_NONBLOCK | os.O_NOCTTY | os.O_CLOEXEC
            )
        except PermissionError:
            raise Denied(paths=[filepath])
        except FileNotFoundError, NotADirectoryError:
            raise FileNotFound(path=filepath)
        except IsADirectoryError:
            raise NotAFile(path=filepath)
        except OSError as error:
            match error.errno:
                case errno.ELOOP | errno.EROFS | errno.ETXTBSY:
                    raise Denied(paths=[filepath])
                case errno.ENXIO | errno.EOPNOTSUPP:
                    raise NotAFile(path=filepath)
                case _:
                    raise

        status: os.stat_result = os.fstat(descriptor)

        if not stat.S_ISREG(status.st_mode):
            os.close(descriptor)
            raise NotAFile(path=filepath)

        if status.st_nlink > 1:
            os.close(descriptor)
            raise Denied(paths=[filepath])

        return descriptor

    def expand(self: Self, glob: Glob, access: Access) -> list[Path]:
        """
        Require that this sandbox grants every right in *access* for every
        regular file *glob* matches under :attr:`root`, and return the paths of
        those files.

        *glob* is matched under :attr:`root` without :attr:`root` being read as
        part of the pattern, and is expanded once, so the paths returned are
        exactly the paths that were checked. Each match is resolved through its
        symlinks by :func:`resolve_path`, and the path it leads to is the one
        checked and returned.

        :param glob: The glob to expand, relative to :attr:`root`.
        :type glob: ~sandbox.glob.Glob
        :param access: The rights to require.
        :type access: ~sandbox.access.Access
        :returns: The absolute paths that the regular files *glob* matches lead
            to.
        :rtype: list[~pathlib.Path]
        :raises Denied: If a regular file *glob* matches leads to a path that is
            not granted all rights in *access*.
        """

        files: dict[Path, None] = {}
        denied: list[Path] = []

        for match in iglob(glob.pattern, root_dir=self.root, recursive=True):
            file: Path = self.root / match

            if not file.is_file():
                continue

            resolved: Path = resolve_path(file)

            if self.allows(resolved, access):
                files[resolved] = None
            else:
                denied.append(file)

        if denied:
            raise Denied(paths=denied)

        return list(files)
