from dataclasses import dataclass
from typing import Self, override

__all__: list[str] = ["Glob"]

MAGIC: frozenset[str] = frozenset("*?[")


def split_prefix(pattern: str) -> tuple[str, str]:
    """
    Split *pattern* into the leading directories that hold no wildcard, and the
    components that follow them.

    :param pattern: The glob pattern to split.
    :type pattern: str
    :returns: The leading directories, which is ``/`` for an absolute pattern that
        names no directory before its wildcards, and the rest of the pattern.
    :rtype: tuple[str, str]
    """

    parts: list[str] = pattern.split("/")
    count: int = 0

    while count < len(parts) - 1 and not any(
        character in MAGIC for character in parts[count]
    ):
        count: int = count + 1

    head: list[str] = parts[:count]
    prefix: str = "/".join(head) if head != [""] else "/"

    return prefix, "/".join(parts[count:])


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
