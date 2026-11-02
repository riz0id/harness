from dataclasses import dataclass
from pathlib import PurePosixPath

from sandbox.access import Access

__all__: list[str] = [
    "DirectoryEntry",
    "Entry",
    "FileEntry",
    "SandboxEntry",
    "SymlinkEntry",
]


@dataclass(frozen=True, slots=True)
class Entry:
    path: PurePosixPath
    access: Access


@dataclass(frozen=True, slots=True)
class FileEntry(Entry):
    pass


@dataclass(frozen=True, slots=True)
class DirectoryEntry(Entry):
    recursive: bool = True


@dataclass(frozen=True, slots=True)
class SymlinkEntry(Entry):
    target: PurePosixPath


type SandboxEntry = FileEntry | DirectoryEntry | SymlinkEntry
