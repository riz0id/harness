from dataclasses import dataclass
from typing import Self, override

__all__: list[str] = ["Glob"]


@dataclass
class Glob:
    """
    A glob pattern over filesystem paths.

    A glob holds only its pattern. :meth:`Sandbox.expand
    <sandbox.Sandbox.expand>` matches a relative pattern against the root of a
    sandbox, so the root is never read as part of the pattern. A pattern may
    match paths outside the root, and the entries of the sandbox decide which
    of its matches are granted. A pattern with no wildcards matches only the
    one path it names.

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
