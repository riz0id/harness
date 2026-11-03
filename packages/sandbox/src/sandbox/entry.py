from dataclasses import dataclass
from pathlib import PurePosixPath

from sandbox.access import Access

__all__: list[str] = [
    "DirectoryEntry",
    "FileEntry",
    "SandboxEntry",
    "SymlinkEntry",
]


@dataclass(frozen=True, slots=True)
class SandboxEntry:
    path: PurePosixPath
    access: Access


@dataclass(frozen=True, slots=True)
class FileEntry(SandboxEntry):
    pass


@dataclass(frozen=True, slots=True)
class DirectoryEntry(SandboxEntry):
    recursive: bool = True


@dataclass(frozen=True, slots=True)
class SymlinkEntry(SandboxEntry):
    target: PurePosixPath
