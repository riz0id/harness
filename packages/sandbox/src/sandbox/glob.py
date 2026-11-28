from dataclasses import dataclass
from pathlib import Path
from typing import Self, override

__all__: list[str] = ["Glob"]


@dataclass
class Glob:
    """
    A glob pattern over filesystem paths.

    A glob holds only its pattern. :meth:`Sandbox.check_file
    <sandbox.Sandbox.check_file>` normalizes it, making a pattern that lies
    under the root of a sandbox relative to that root, and
    :meth:`Sandbox.expand <sandbox.Sandbox.expand>` matches a relative pattern
    against that root, so the root is never read as part of the pattern. A
    pattern may match paths outside the root, and the entries of the sandbox
    decide which of its matches are granted. A pattern with no wildcards
    matches only the one path it names.

    :ivar pattern: The glob pattern, in which ``**`` matches any number of
        directories.
    :vartype pattern: str
    """

    pattern: str

    @override
    def __str__(self: Self) -> str:
        """
        Return the pattern of this glob.

        :returns: :attr:`pattern`.
        :rtype: str
        """

        return self.pattern

    @property
    def start(self: Self) -> Path:
        parts: list[str] = []

        for part in Path(self.pattern).parts:
            if any(character in part for character in "*?["):
                break

            parts.append(part)

        return Path(*parts)
