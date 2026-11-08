from collections.abc import Hashable
from dataclasses import dataclass

__all__: list[str] = ["Node"]


@dataclass(frozen=True, slots=True)
class Node[K: Hashable, V]:
    """
    A single node of a :class:`Tree`, holding one key of a path.

    A node carries the one key it stands for rather than the whole path leading
    to it, so the path it denotes is the keys along the chain of nodes leading
    to it. The key of a root node is the key its tree is rooted at.

    :ivar key: The key this node stands for.
    :vartype key: K
    :ivar value: The payload attached to the path this node denotes, or
        :data:`None` if this node exists only because a longer path passes
        through it.
    :vartype value: V | None
    """

    key: K
    value: V | None = None
