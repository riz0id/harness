import ctypes
import errno
import os
import posixpath
import re
import stat
import sys
import time
import unicodedata
from collections.abc import Generator, Iterable
from contextlib import contextmanager
from dataclasses import dataclass, replace
from glob import translate
from io import BufferedRandom, BufferedReader, BufferedWriter, TextIOWrapper
from pathlib import Path
from typing import Self

import pygtrie

from sandbox.access import access_code
from sandbox.entry import (
    DirectoryEntry,
    FileEntry,
    SandboxEntry,
    SymlinkEntry,
    normalize_path,
)
from sandbox.expansion import Expansion
from sandbox.glob import Glob, split_prefix
from sandbox.spec import Access

__all__: list[str] = [
    "Access",
    "DirectoryEntry",
    "EntryTrie",
    "Expansion",
    "FileEntry",
    "Glob",
    "Sandbox",
    "SandboxEntry",
    "SymlinkEntry",
]

type EntryTrie = pygtrie.Trie[tuple[str, ...], SandboxEntry, str]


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
CREATE_MODE: int = 0o666
DENIED: frozenset[int] = frozenset(
    {errno.EACCES, errno.EPERM, errno.ELOOP, errno.EROFS, errno.ETXTBSY}
)
MISSING: frozenset[int] = frozenset(
    {errno.ENOENT, errno.ENOTDIR, errno.EISDIR, errno.ENXIO, errno.EOPNOTSUPP}
)


def denied(path: Path) -> PermissionError:
    return PermissionError(errno.EACCES, os.strerror(errno.EACCES), str(path))


def missing(path: Path) -> FileNotFoundError:
    return FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), str(path))


@contextmanager
def reported_as(path: Path) -> Generator[None]:
    try:
        yield
    except OSError as error:
        if error.errno in DENIED:
            raise denied(path)

        if error.errno in MISSING:
            raise missing(path)

        raise


def open_without_symlinks(path: Path, flags: int) -> int:
    """
    Open *path* with *flags*, failing with :data:`errno.ELOOP` if any component
    of *path* is a symbolic link. A file that *flags* create is given the
    permissions :data:`CREATE_MODE`, less the umask.

    :param path: The path to open.
    :type path: ~pathlib.Path
    :param flags: The flags to open *path* with.
    :type flags: int
    :returns: The descriptor of the opened file.
    :rtype: int
    :raises OSError: If the open fails.
    """

    if sys.platform == "darwin":
        return os.open(path, flags | os.O_NOFOLLOW_ANY, CREATE_MODE)

    if flags & os.O_PATH:
        flags: int = flags & (os.O_PATH | os.O_CLOEXEC | os.O_DIRECTORY | os.O_NOFOLLOW)

    libc: ctypes.CDLL = ctypes.CDLL(None, use_errno=True)
    how: OpenHow = OpenHow(flags=flags, mode=CREATE_MODE, resolve=RESOLVE_NO_SYMLINKS)
    descriptor: int = libc.syscall(
        SYS_OPENAT2, AT_FDCWD, os.fsencode(path), ctypes.byref(how), ctypes.sizeof(how)
    )

    if descriptor == -1:
        code: int = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(path))

    return descriptor


def open_regular_file(resolved: Path, flags: int, filepath: Path) -> int:
    """
    Open *resolved* with *flags*, failing unless it is a regular file with a
    single hard link.

    :param resolved: The path to open, resolved through its symlinks.
    :type resolved: ~pathlib.Path
    :param flags: The access and creation flags to open *resolved* with.
    :type flags: int
    :param filepath: The path as the caller gave it, named in the errors raised.
    :type filepath: ~pathlib.Path
    :returns: The descriptor of the opened file, owned by the caller.
    :rtype: int
    :raises PermissionError: If the operating system denies access to the file, a
        component of *resolved* changes to a symbolic link, or the file has more
        than one hard link.
    :raises FileNotFoundError: If no regular file exists at *resolved*.
    """

    with reported_as(filepath):
        descriptor: int = open_without_symlinks(
            resolved, flags | os.O_NONBLOCK | os.O_NOCTTY | os.O_CLOEXEC
        )

    status: os.stat_result = os.fstat(descriptor)

    if not stat.S_ISREG(status.st_mode):
        os.close(descriptor)
        raise missing(filepath)

    if status.st_nlink > 1:
        os.close(descriptor)
        raise denied(filepath)

    return descriptor


@contextmanager
def track_descriptor(descriptors: set[int], descriptor: int) -> Generator[int]:
    """
    Yield *descriptor* while it is recorded in *descriptors*, and close it once
    the block it was yielded to has exited.

    :param descriptors: The descriptors that a sandbox has open and owns.
    :type descriptors: set[int]
    :param descriptor: The descriptor to track.
    :type descriptor: int
    :yields: The descriptor tracked.
    :ytype: int
    """

    descriptors.add(descriptor)

    try:
        yield descriptor
    finally:
        descriptors.discard(descriptor)
        os.close(descriptor)


@dataclass(init=False, slots=True)
class Sandbox:
    """
    An access-control policy for filesystem paths resolved against *root*.

    A sandbox maps paths to the :class:`~sandbox.spec.Access` rights granted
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

    A sandbox follows a symlink only if a
    :class:`~sandbox.entry.SymlinkEntry` declares it as the filesystem has it,
    and denies a path that passes through any other symlink. The paths of
    entries are resolved by :meth:`resolve`, as the paths looked up are, so an
    entry applies however the location it names is reached.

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
    :ivar descriptors: The descriptors opened by :meth:`open` and :meth:`create`
        that have not yet been closed.
    :vartype descriptors: set[int]
    """

    root: Path
    entries: EntryTrie
    casefold: bool
    descriptors: set[int]

    def __init__(self: Self, root: Path, entries: Iterable[SandboxEntry] = ()) -> None:
        """
        Construct a sandbox resolving paths against *root* and granting rights
        by *entries*.

        :param root: The directory that paths are resolved against. It is
            resolved through its symlinks once, here.
        :type root: ~pathlib.Path
        :param entries: The entries describing the rights granted by this
            sandbox. A :class:`~sandbox.entry.SymlinkEntry` is held at the
            location of its link, and its rights are also granted at its
            target by a recursive :class:`~sandbox.entry.DirectoryEntry`. The
            path of every other entry is resolved by :meth:`resolve`. Entries
            whose paths come to the same location are collapsed, with the last
            such entry taking precedence. If the volume holding *root* is
            case-insensitive, entries are keyed by their paths folded by
            :meth:`key`.
        :type entries: ~collections.abc.Iterable[SandboxEntry]
        :raises PermissionError: If the path of an entry passes through a symlink that
            *entries* do not declare as the filesystem has it.
        :raises FileNotFoundError: If *root* does not exist, or the symlinks that
            the path of an entry passes through form a cycle.
        """

        self.root: Path = Path(os.path.realpath(root, strict=True))

        self.casefold: bool = (
            sys.platform == "darwin" and os.pathconf(self.root, PC_CASE_SENSITIVE) == 0
        )
        self.descriptors: set[int] = set()
        normalized: list[SandboxEntry] = [
            entry.normalize_entry(self.root) for entry in entries
        ]
        self.entries: EntryTrie = pygtrie.Trie(
            (self.key(entry.path), entry)
            for entry in normalized
            if isinstance(entry, SymlinkEntry)
        )

        for entry in normalized:
            if isinstance(entry, SymlinkEntry):
                granted: SandboxEntry = DirectoryEntry(
                    self.resolve(entry.target), entry.access
                )
            else:
                granted: SandboxEntry = replace(entry, path=self.resolve(entry.path))

            self.entries[self.key(granted.path)] = granted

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
        :attr:`Access.NONE <sandbox.spec.Access.NONE>` if there
        is no such ancestor.

        :param path: The path to resolve, relative to :attr:`root` if it is not absolute.
        :type path: ~pathlib.Path
        :returns: The rights granted for *path*.
        :rtype: ~sandbox.spec.Access
        """

        key: tuple[str, ...] = self.key(normalize_path(path, self.root))
        entry: SandboxEntry | None = self.entries.get(key)

        return self.inherited(key) if entry is None else entry.access

    def inherited(self: Self, key: tuple[str, ...]) -> Access:
        """
        Return the access rights that a path with the key *key* inherits from the
        deepest recursive :class:`~sandbox.entry.DirectoryEntry` above it.

        :param key: The key of the path, as :meth:`key` returns it.
        :type key: tuple[str, ...]
        :returns: The rights inherited, or :attr:`Access.NONE <sandbox.spec.Access.NONE>`
            if no recursive entry is above the path.
        :rtype: ~sandbox.spec.Access
        """

        access: Access = Access.NONE

        for step in self.entries.prefixes(key):
            entry: SandboxEntry = step.value

            if (
                step.key != key
                and isinstance(entry, DirectoryEntry)
                and entry.recursive
            ):
                access: Access = entry.access

        return access

    def allows(self: Self, path: Path, access: Access) -> bool:
        """
        Check that this sandbox grants every right in *access* for *path*.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to check for. Compound flags are satisfied
            only if all of their constituent rights are granted, and
            :attr:`Access.NONE <sandbox.spec.Access.NONE>` is
            always satisfied.
        :type access: ~sandbox.spec.Access
        :returns: :data:`True` if *path* is granted all rights in *access*.
        :rtype: bool
        """

        return access in self[path]

    def resolve(self: Self, path: Path) -> Path:
        """
        Resolve *path* against :attr:`root` through its symlinks.

        The components of *path* are walked in order. A component is followed
        as a symlink only if the filesystem and :attr:`entries` agree on it:
        it is a symlink, and the :class:`~sandbox.entry.SymlinkEntry` held for
        its location names the target it has. The walk then continues from
        that target. A component that does not exist is not a symlink.

        The symlinks of *path* form a cycle if walking the target of a symlink
        leads back to that symlink before the walk of its target has ended. A
        symlink that is met again after the walk of its target has ended is
        followed again.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :returns: The absolute path that *path* leads to, which holds no
            symlinks.
        :rtype: ~pathlib.Path
        :raises PermissionError: If the filesystem and :attr:`entries` disagree on
            whether a component of *path* is a symlink, or on where it leads.
        :raises FileNotFoundError: If the symlinks of *path* form a cycle.
        """

        pending: list[str | tuple[str, ...]] = [*reversed((self.root / path).parts[1:])]
        following: set[tuple[str, ...]] = set()
        current: Path = Path("/")

        while len(pending) > 0:
            part: str | tuple[str, ...] = pending.pop()

            if isinstance(part, tuple):
                following.remove(part)
                continue

            candidate: Path = normalize_path(Path(part), current)
            key: tuple[str, ...] = self.key(candidate)
            entry: SandboxEntry | None = self.entries.get(key)
            declared: Path | None = (
                entry.target if isinstance(entry, SymlinkEntry) else None
            )
            actual: Path | None = (
                current / os.readlink(candidate) if candidate.is_symlink() else None
            )

            if declared is None and actual is None:
                current: Path = candidate
            elif (
                declared is None
                or actual is None
                or self.key(declared) != self.key(actual)
            ):
                raise denied(path)
            elif key in following:
                raise missing(path)
            else:
                following.add(key)
                pending.append(key)
                pending.extend(reversed(declared.parts[1:]))
                current: Path = Path("/")

        return current

    def check(self: Self, path: Path, access: Access) -> Path:
        """
        Require that this sandbox grants every right in *access* for the path
        *path* leads to.

        *path* is resolved through its symlinks by :meth:`resolve`, so the
        rights checked are those of the path that reading or writing *path*
        would reach.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.spec.Access
        :returns: The absolute path that *path* leads to.
        :rtype: ~pathlib.Path
        :raises PermissionError: If the path *path* leads to is not granted all rights
            in *access*, or *path* passes through a symlink that the entries
            of this sandbox do not declare as the filesystem has it.
        :raises FileNotFoundError: If the symlinks of *path* form a cycle.
        """

        resolved: Path = self.resolve(path)

        if self.allows(resolved, access):
            return resolved
        else:
            raise denied(path)

    def check_tree(self: Self, path: Path, access: Access) -> Path:
        """
        Require that this sandbox grants every right in *access* for the path
        *path* leads to, and for every entry below it if that is a directory.

        *path* is checked by :meth:`check`. A command that walks a directory
        reaches every path below it, so when the path leads to a directory, each
        entry of this sandbox below it must also grant every right in *access*.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.spec.Access
        :returns: The absolute path that *path* leads to.
        :rtype: ~pathlib.Path
        :raises PermissionError: If the path *path* leads to, or an entry below it,
            is not granted all rights in *access*, or *path* passes through a
            symlink that the entries of this sandbox do not declare as the
            filesystem has it.
        :raises FileNotFoundError: If the symlinks of *path* form a cycle.
        """

        resolved: Path = self.check(path, access)
        key: tuple[str, ...] = self.key(resolved)

        if os.path.isdir(resolved) and self.entries.has_subtrie(key):
            for _, entry in self.entries.iteritems(prefix=key):
                if access not in entry.access:
                    raise denied(path)

        return resolved

    def check_file(self: Self, path: Path, access: Access) -> Path:
        """
        Require that *path* names an existing regular file that this sandbox
        grants every right in *access* for.

        *path* is resolved through its symlinks by :meth:`check`, so the file
        checked is the one *path* leads to.

        :param path: The path to resolve, relative to :attr:`root` if it is not
            absolute.
        :type path: ~pathlib.Path
        :param access: The rights to require.
        :type access: ~sandbox.spec.Access
        :returns: The absolute path that *path* leads to.
        :rtype: ~pathlib.Path
        :raises PermissionError: If the path *path* leads to is not granted all
            rights in *access*, or the operating system denies access to it.
        :raises FileNotFoundError: If no regular file exists at *path*.
        """

        resolved: Path = self.check(path, access)

        with reported_as(path):
            status: os.stat_result = resolved.stat()

        if stat.S_ISREG(status.st_mode):
            return resolved
        else:
            raise missing(path)

    @contextmanager
    def open(self: Self, filepath: Path, access: Access) -> Generator[int]:
        """
        Open the regular file *filepath* leads to with the rights in *access*,
        if this sandbox grants every one of them for it.

        *filepath* is resolved through its symlinks and checked by
        :meth:`check_file`, and the path it leads to is opened without following any
        symlink, so the file opened is the one checked. The descriptor is open
        for reading if *access* includes
        :attr:`Access.READ <sandbox.spec.Access.READ>`, for writing if it
        includes :attr:`Access.WRITE <sandbox.spec.Access.WRITE>`, and for
        execution only otherwise.

        :param filepath: The path to open, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :param access: The rights to open *filepath* with.
        :type access: ~sandbox.spec.Access
        :yields: The descriptor of the opened file. The sandbox closes it when the
            block it is yielded to exits, and holds it in :attr:`descriptors` until
            then.
        :ytype: int
        :raises PermissionError: If *access* is
            :attr:`Access.NONE <sandbox.spec.Access.NONE>`, the path
            *filepath* leads to is not granted every right in *access*, a
            component of that path changes to a symbolic link
            after the check, the file has more than one hard link, or the
            operating system denies access to it.
        :raises FileNotFoundError: If no regular file exists at *filepath*, or the
            symlinks of *filepath* form a cycle.
        """

        mode: int | None = access_code(access)

        if mode is None:
            raise denied(filepath)

        resolved: Path = self.check_file(filepath, access)

        with track_descriptor(
            self.descriptors, descriptor=open_regular_file(resolved, mode, filepath)
        ) as descriptor:
            yield descriptor

    @contextmanager
    def create(self: Self, filepath: Path) -> Generator[int]:
        """
        Create the file *filepath* leads to, or empty it if it exists, if this
        sandbox grants :attr:`Access.WRITE <sandbox.spec.Access.WRITE>` for it.

        *filepath* is resolved through its symlinks and checked by :meth:`check`,
        and the path it leads to is opened without following any symlink, so the
        file created or emptied is the one checked. The parent directories of the
        file must already exist. The file is emptied only once it is known to be a
        regular file with a single hard link.

        :param filepath: The path to create, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :yields: The descriptor of the empty file, open for writing. The sandbox
            closes it when the block it is yielded to exits, and holds it in
            :attr:`descriptors` until then.
        :ytype: int
        :raises PermissionError: If the path *filepath* leads to is not granted
            :attr:`Access.WRITE <sandbox.spec.Access.WRITE>`, a component of that
            path changes to a symbolic link after the check, the file has more than
            one hard link, or the operating system denies access to it.
        :raises FileNotFoundError: If a parent directory of the file does not
            exist, the path it leads to is not a regular file, or the symlinks of
            *filepath* form a cycle.
        """

        resolved: Path = self.check(path=filepath, access=Access.WRITE)

        with track_descriptor(
            self.descriptors,
            descriptor=open_regular_file(resolved, os.O_WRONLY | os.O_CREAT, filepath),
        ) as descriptor:
            os.ftruncate(descriptor, 0)
            yield descriptor

    @contextmanager
    def append(self: Self, filepath: Path) -> Generator[int]:
        """
        Create the file *filepath* leads to if it does not exist, and open it for
        writing at its end, if this sandbox grants
        :attr:`Access.WRITE <sandbox.spec.Access.WRITE>` for it.

        *filepath* is resolved through its symlinks and checked by :meth:`check`,
        and the path it leads to is opened without following any symlink, so the
        file written is the one checked. The parent directories of the file must
        already exist. The file is not truncated.

        :param filepath: The path to append to, relative to :attr:`root` if it is
            not absolute.
        :type filepath: ~pathlib.Path
        :yields: The descriptor of the file, open for writing at its end. The
            sandbox closes it when the block it is yielded to exits, and holds it in
            :attr:`descriptors` until then.
        :ytype: int
        :raises PermissionError: If the path *filepath* leads to is not granted
            :attr:`Access.WRITE <sandbox.spec.Access.WRITE>`, a component of that
            path changes to a symbolic link after the check, the file has more than
            one hard link, or the operating system denies access to it.
        :raises FileNotFoundError: If a parent directory of the file does not
            exist, the path it leads to is not a regular file, or the symlinks of
            *filepath* form a cycle.
        """

        resolved: Path = self.check(path=filepath, access=Access.WRITE)

        with track_descriptor(
            self.descriptors,
            descriptor=open_regular_file(
                resolved, os.O_WRONLY | os.O_CREAT | os.O_APPEND, filepath
            ),
        ) as descriptor:
            yield descriptor

    @contextmanager
    def open_text(
        self: Self, filepath: Path, *, encoding: str, newline: str
    ) -> Generator[TextIOWrapper]:
        """
        Open the regular file *filepath* leads to for reading, as a text file object
        decoded with *encoding* and *newline*, if this sandbox grants
        :attr:`Access.READ <sandbox.spec.Access.READ>` for it.

        The file object uses the descriptor that :meth:`open` yields, which is
        closed when the block of the file object exits.

        :param filepath: The path to open, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :param encoding: The encoding of the text file object.
        :type encoding: str
        :param newline: The newline handling of the text file object.
        :type newline: str
        :yields: The text file object, open for reading.
        :ytype: ~io.TextIOWrapper
        """

        with (
            self.open(filepath=filepath, access=Access.READ) as descriptor,
            os.fdopen(
                fd=descriptor,
                mode="r",
                encoding=encoding,
                newline=newline,
                closefd=False,
            ) as file,
        ):
            yield file

    @contextmanager
    def open_binary(self: Self, filepath: Path) -> Generator[BufferedReader]:
        """
        Open the regular file *filepath* leads to for reading, as a binary file
        object, if this sandbox grants :attr:`Access.READ <sandbox.spec.Access.READ>`
        for it.

        The file object uses the descriptor that :meth:`open` yields, which is
        closed when the block of the file object exits.

        :param filepath: The path to open, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :yields: The binary file object, open for reading.
        :ytype: ~io.BufferedReader
        """

        with (
            self.open(filepath=filepath, access=Access.READ) as descriptor,
            os.fdopen(fd=descriptor, mode="rb", closefd=False) as file,
        ):
            yield file

    @contextmanager
    def open_read_write(self: Self, filepath: Path) -> Generator[BufferedRandom]:
        """
        Open the regular file *filepath* leads to for reading and writing, as a
        binary file object, if this sandbox grants
        :attr:`Access.WRITE <sandbox.spec.Access.WRITE>` for it.

        The file object uses the descriptor that :meth:`open` yields, which is
        closed when the block of the file object exits.

        :param filepath: The path to open, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :yields: The binary file object, open for reading and writing.
        :ytype: ~io.BufferedRandom
        """

        with (
            self.open(filepath=filepath, access=Access.WRITE) as descriptor,
            os.fdopen(fd=descriptor, mode="r+b", closefd=False) as file,
        ):
            yield file

    @contextmanager
    def create_file(self: Self, filepath: Path) -> Generator[BufferedWriter]:
        """
        Create the file *filepath* leads to, or empty it if it exists, and yield a
        binary file object open for writing to it, if this sandbox grants
        :attr:`Access.WRITE <sandbox.spec.Access.WRITE>` for it.

        The file object uses the descriptor that :meth:`create` yields, which is
        closed when the block of the file object exits.

        :param filepath: The path to create, relative to :attr:`root` if it is not
            absolute.
        :type filepath: ~pathlib.Path
        :yields: The binary file object open for writing.
        :ytype: ~io.BufferedWriter
        """

        with (
            self.create(filepath=filepath) as descriptor,
            os.fdopen(fd=descriptor, mode="wb", closefd=False) as file,
        ):
            yield file

    def reachable(self: Self, directory: Path, access: Access) -> bool:
        """
        Check whether this sandbox can grant *access* to a path below *directory*.

        :param directory: The absolute, normalized directory.
        :type directory: ~pathlib.Path
        :param access: The rights to check for.
        :type access: ~sandbox.spec.Access
        :returns: :data:`False` if no entry at or below *directory* grants *access*,
            and no recursive entry above it does.
        :rtype: bool
        """

        key: tuple[str, ...] = self.key(directory)
        entry: SandboxEntry | None = self.entries.get(key)
        granted: Access = (
            entry.access
            if isinstance(entry, DirectoryEntry) and entry.recursive
            else self.inherited(key)
        )

        return access in granted or self.entries.has_subtrie(key)

    def expand(self: Self, glob: Glob, access: Access, deadline: float) -> Expansion:
        """
        Split the regular files *glob* matches by whether this sandbox grants
        every right in *access* for them.

        A relative *glob* is matched against :attr:`root`, and an absolute *glob*
        is matched as written. The walk starts at the leading directories of the
        pattern that hold no wildcard, and it does not enter a directory below
        which this sandbox grants *access* to nothing, so a broad pattern costs
        no more than the paths the sandbox describes. Directories that are not
        entered are not reported in :attr:`~sandbox.expansion.Expansion.denied`.
        Symbolic links to directories are not entered. Each match is resolved
        through its symlinks by :meth:`resolve`, and the path it leads to is the
        one checked. A match that :meth:`resolve` denies is counted among the
        files the rights are not granted for.

        :param glob: The glob to expand, relative to :attr:`root` if it is not
            absolute.
        :type glob: ~sandbox.glob.Glob
        :param access: The rights to require.
        :type access: ~sandbox.spec.Access
        :param deadline: The :func:`time.monotonic` time by which the walk must end.
        :type deadline: float
        :returns: The regular files *glob* matches, split into those that lead
            to a path granted all rights in *access* and those that do not.
        :rtype: ~sandbox.expansion.Expansion
        :raises TimeoutError: If *deadline* passes before the walk ends.
        """

        parts: tuple[str, str] = split_prefix(glob.pattern)
        prefix: str = parts[0]
        rest: str = parts[1]
        matcher: re.Pattern[str] = re.compile(
            translate(glob.pattern, recursive=True, include_hidden=True)
        )
        depth: int | None = None if "**" in rest else rest.count("/") + 1
        files: dict[Path, None] = {}
        denied: list[Path] = []
        pending: list[tuple[Path, str, int]] = [
            (normalize_path(Path(prefix), self.root), prefix, 0)
        ]

        while pending:
            if time.monotonic() >= deadline:
                raise TimeoutError()

            directory, text, level = pending.pop()

            try:
                children: list[os.DirEntry[str]] = list(os.scandir(directory))
            except OSError:
                continue

            for child in children:
                child_path: Path = directory / child.name
                child_text: str = posixpath.join(text, child.name)

                if child.is_dir(follow_symlinks=False):
                    if (depth is None or level + 1 < depth) and self.reachable(
                        child_path, access
                    ):
                        pending.append((child_path, child_text, level + 1))
                    continue

                if not matcher.fullmatch(child_text) or not child_path.is_file():
                    continue

                try:
                    resolved: Path = self.resolve(child_path)
                except PermissionError:
                    denied.append(child_path)
                    continue

                if self.allows(resolved, access):
                    files[resolved] = None
                else:
                    denied.append(child_path)

        return Expansion(allowed=list(files), denied=denied)
