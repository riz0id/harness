from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Self, cast, override

from rosetree.tree import BaseTree, FrozenTree

__all__: list[str] = ["Node", "Tree"]

type Path[K: Hashable] = tuple[K, ...]

type Subtree[K: Hashable, V] = FrozenTree[Node[K, V], Node[K, V]]

type Nodes[K: Hashable, V] = BaseTree[Node[K, V], Node[K, V]]

type Seed[K: Hashable, V] = tuple[K, Mapping[Path[K], V]]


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


def unfold_node[K: Hashable, V](
    seed: Seed[K, V],
) -> tuple[Node[K, V], Sequence[Seed[K, V]]]:
    """
    Expand *seed* into the node it keys and the seeds of its children.

    A seed pairs the key of a node with the payloads held below it, keyed by
    the keys remaining under that node. The payload keyed by the empty path
    belongs to the node itself, and the rest are grouped by their first key
    into one seed per child, in the order their keys were first seen. This is
    the step function handed to
    :meth:`FrozenTree.unfold <rosetree.tree.BaseTree.unfold>`, which supplies
    the recursion.

    :param seed: The key of a node paired with the payloads held below it.
    :type seed: Seed[K, V]
    :returns: The node keyed by *seed* and the seeds of its children.
    :rtype: tuple[Node[K, V], ~collections.abc.Sequence[Seed[K, V]]]
    """

    key, items = seed
    groups: dict[K, dict[Path[K], V]] = {}

    for path, value in items.items():
        if path:
            groups.setdefault(path[0], {})[path[1:]] = value

    children: list[Seed[K, V]] = [(head, group) for head, group in groups.items()]

    return Node(key=key, value=items.get(())), children


def locate_subtree[K: Hashable, V](
    tree: Subtree[K, V], path: Path[K]
) -> Subtree[K, V] | None:
    """
    Descend *tree* to the subtree rooted at *path*.

    The keys of *path* are matched against the keys of the nodes of *tree*,
    starting below its root, so the empty path locates *tree* itself.

    Descent is typed against :class:`BaseTree <rosetree.tree.BaseTree>`, the
    read-only interface by which the children of a node are declared, and the
    result is narrowed back to the immutable tree that the children of a
    :class:`FrozenTree <rosetree.tree.FrozenTree>` are.

    :param tree: The tree to descend.
    :type tree: Subtree[K, V]
    :param path: The path to descend to.
    :type path: Path[K]
    :returns: The subtree rooted at *path*, or :data:`None` if *tree* has no
        node for it.
    :rtype: Subtree[K, V] | None
    """

    subtree: Nodes[K, V] = tree

    for key in path:
        for child in subtree:
            if child.node.key == key:
                subtree = child
                break
        else:
            return None

    return cast(Subtree[K, V], subtree)


@dataclass(frozen=False, init=False, slots=True)
class Tree[K: Hashable, V]:
    """
    A payload attached to each of a set of paths, held as a rose tree.

    A tree holds one :class:`Node` per key rather than one per path, so the
    paths of a tree share the nodes of their common prefixes and a path is
    denoted by the chain of nodes leading to it. Nodes that no path of its own
    ends at carry no payload, which is how the prefixes implied by a longer
    path are represented.

    A path is a tuple of keys taken relative to the root of the tree, which the
    empty path addresses, so the key a tree is rooted at is not a key of any
    path the tree holds.

    The nodes are held in a :class:`FrozenTree <rosetree.tree.FrozenTree>`,
    whose operations are available through :attr:`tree` for anything this class
    does not expose.

    :ivar tree: The nodes of this tree, rooted at the key it was constructed
        with.
    :vartype tree: Subtree[K, V]
    """

    tree: Subtree[K, V]

    def __init__(self: Self, root: K, items: Iterable[tuple[Path[K], V]] = ()) -> None:
        """
        Construct a tree attaching the payload of each of *items* to its path.

        :param root: The key the constructed tree is rooted at, which no path
            of *items* names.
        :type root: K
        :param items: The paths of this tree, each paired with the payload to
            attach to it. Paths holding the same keys are collapsed, with the
            last such path taking precedence.
        :type items: ~collections.abc.Iterable[tuple[Path[K], V]]
        """

        keyed: dict[Path[K], V] = dict(items)
        seed: Seed[K, V] = (root, keyed)

        self.tree: Subtree[K, V] = FrozenTree.unfold(unfold_node, seed)

    @classmethod
    def from_subtree(cls, tree: Subtree[K, V]) -> Self:
        """
        Construct a tree holding the nodes of *tree*.

        The nodes are taken as they are, so *tree* decides which paths carry a
        payload rather than :meth:`__init__`.

        :param tree: The nodes of the tree to construct, rooted at the node its
            paths are taken relative to.
        :type tree: Subtree[K, V]
        :returns: A tree holding the nodes of *tree*.
        :rtype: Self
        """

        instance: Self = cls.__new__(cls)
        instance.tree = tree

        return instance

    @property
    def root(self: Self) -> K:
        """
        The key this tree is rooted at.

        The root key names no path of this tree, as the paths of a tree are
        taken relative to its root, so it is the key a path is rebuilt against
        rather than one a path is resolved through.

        :returns: The key this tree is rooted at.
        :rtype: K
        """

        return self.tree.node.key

    def __getitem__(self: Self, path: Path[K]) -> V:
        """
        Return the payload this tree attaches to *path*.

        :param path: The path to resolve.
        :type path: Path[K]
        :returns: The payload attached to *path*.
        :rtype: V
        :raises KeyError: If this tree has no node for *path*, or the node it
            has carries no payload.
        """

        subtree: Subtree[K, V] | None = locate_subtree(self.tree, path)

        if subtree is None or subtree.node.value is None:
            raise KeyError(path)

        return subtree.node.value

    def __contains__(self: Self, path: Path[K]) -> bool:
        """
        Check that this tree attaches a payload to *path*.

        A path that only a longer path passes through is not contained in the
        tree, even though it has a node of its own.

        :param path: The path to resolve.
        :type path: Path[K]
        :returns: :data:`True` if a payload is attached to *path*.
        :rtype: bool
        """

        subtree: Subtree[K, V] | None = locate_subtree(self.tree, path)

        return subtree is not None and subtree.node.value is not None

    def __iter__(self: Self) -> Iterator[tuple[Path[K], V]]:
        """
        Iterate over the paths of this tree paired with their payloads.

        Paths are yielded in pre-order, so a path is yielded before the paths
        it is a prefix of. Nodes carrying no payload are skipped.

        :returns: The paths of this tree, each paired with its payload.
        :rtype: ~collections.abc.Iterator[tuple[Path[K], V]]
        """

        for nodes in self.tree.iter_paths():
            value: V | None = nodes[-1].value

            if value is not None:
                yield tuple(node.key for node in nodes[1:]), value

    def paths(self: Self) -> Iterator[Path[K]]:
        """
        Iterate over the paths of this tree that carry a payload.

        :returns: The paths of this tree, in pre-order.
        :rtype: ~collections.abc.Iterator[Path[K]]
        """

        return (path for path, _ in self)

    def subtree(self: Self, path: Path[K]) -> Self | None:
        """
        Return the tree of the paths of this tree lying under *path*.

        :param path: The path to root the returned tree at.
        :type path: Path[K]
        :returns: The tree rooted at *path*, or :data:`None` if this tree has
            no node for *path*.
        :rtype: Self | None
        """

        subtree: Subtree[K, V] | None = locate_subtree(self.tree, path)

        if subtree is None:
            return None

        return type(self).from_subtree(subtree)

    def map[S](self: Self, f: Callable[[V], S]) -> Tree[K, S]:
        """
        Apply *f* to every payload of this tree, keeping its shape.

        :param f: The function to apply to each payload. It is not applied to
            the nodes that carry no payload, which are carried over as they
            are.
        :type f: ~collections.abc.Callable[[V], S]
        :returns: A tree of the same shape attaching *f* of each payload of
            this tree to its path.
        :rtype: Tree[K, S]
        """

        def apply(node: Node[K, V], children: Sequence[Subtree[K, S]]) -> Subtree[K, S]:
            value: S | None = None if node.value is None else f(node.value)

            return FrozenTree(Node(node.key, value), children)

        return Tree[K, S].from_subtree(self.tree.fold(apply))

    def filter(self: Self, pred: Callable[[Node[K, V]], bool]) -> Self | None:
        """
        Drop the nodes of this tree that do not satisfy *pred*.

        A node is dropped along with every node below it, so the paths of the
        returned tree are those whose every node satisfies *pred*.

        :param pred: The predicate each node is checked against.
        :type pred: ~collections.abc.Callable[[Node[K, V]], bool]
        :returns: A tree of the nodes satisfying *pred*, or :data:`None` if the
            root of this tree does not satisfy it.
        :rtype: Self | None
        """

        subtree: Subtree[K, V] | None = self.tree.filter(pred)

        if subtree is None:
            return None

        return type(self).from_subtree(subtree)

    @override
    def __hash__(self: Self) -> int:
        """
        Return a hash of the nodes of this tree.

        The hash is that of the :class:`FrozenTree <rosetree.tree.FrozenTree>`
        holding the nodes, which hashes the tree whole, so trees attaching the
        same payloads to the same paths hash alike, as they also compare equal.

        The nodes hashed are those held at the time the hash is asked for, and
        nothing is kept between calls, so replacing :attr:`tree` is reported
        faithfully rather than leaving behind the hash of nodes no longer held.
        A tree must therefore not be assigned to for as long as a :class:`dict`
        or a :class:`set` holds it, which would go on filing it under the hash
        of the nodes it held when it was inserted.

        :returns: A hash of the nodes of this tree.
        :rtype: int
        :raises TypeError: If a payload of this tree is unhashable.
        """

        return hash(self.tree)

    @override
    def __str__(self: Self) -> str:
        """
        Render this tree as the keys of its nodes, one node to a line.

        :returns: An indented rendering of the nodes of this tree.
        :rtype: str
        """

        return self.tree.map(lambda node: node.key).pretty(style="long")
