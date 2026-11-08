from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass
from typing import Self

from sandbox.tree.node import Node

__all__: list[str] = ["Path", "Seed"]

type Path[K: Hashable] = tuple[K, ...]


@dataclass(frozen=True, slots=True)
class Seed[K: Hashable, V]:
    """
    The key of a node paired with the payloads held below it.

    The payloads are keyed by the keys remaining under the node, so the payload
    keyed by the empty path belongs to the node itself.

    :ivar key: The key of the node this seed unfolds into.
    :vartype key: K
    :ivar items: The payloads held below the node.
    :vartype items: ~collections.abc.Mapping[Path[K], V]
    """

    key: K
    items: Mapping[Path[K], V]

    def unfold(self: Self) -> tuple[Node[K, V], Sequence[Seed[K, V]]]:
        """
        Expand this seed into the node it keys and the seeds of its children.

        The node takes :attr:`key` and the payload :attr:`items` holds under the
        empty path, and the rest of :attr:`items` are grouped by their first key
        into one :class:`Seed` per child, in the order their keys were first
        seen. This is the step function handed to
        :meth:`FrozenTree.unfold <rosetree.tree.BaseTree.unfold>`, which
        supplies the recursion.

        :returns: The node keyed by this seed and the seeds of its children.
        :rtype: tuple[Node[K, V], ~collections.abc.Sequence[Seed[K, V]]]
        """

        groups: dict[K, dict[Path[K], V]] = {}

        for path, value in self.items.items():
            if path:
                groups.setdefault(path[0], {})[path[1:]] = value

        children: list[Seed[K, V]] = [
            Seed(head, group) for head, group in groups.items()
        ]

        return Node(key=self.key, value=self.items.get(())), children
