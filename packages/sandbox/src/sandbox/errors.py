from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Self, override

__all__: list[str] = ["SandboxError"]


@dataclass(frozen=True, slots=True)
class SandboxError(Exception):
    root: Path
    path: PurePosixPath

    @override
    def __str__(self: Self) -> str:
        return f"path escapes the sandbox root {self.root}: {self.path}"
