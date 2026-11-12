from dataclasses import dataclass
from typing import Self, override

__all__: list[str] = ["Glob"]


@dataclass
class Glob:
    """
    A glob pattern over the paths in the workspace.

    A glob holds only its pattern. :meth:`Sandbox.check_file
    <sandbox.Sandbox.check_file>` normalizes it to a pattern relative to the
    root of a sandbox, and :meth:`Sandbox.expand <sandbox.Sandbox.expand>`
    matches it under that root, so the root is never read as part of the
    pattern. A pattern with no wildcards matches only the one path it names.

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
