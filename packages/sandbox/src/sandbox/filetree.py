from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Self, override

from sandbox.tree import Node, Tree

__all__: list[str] = ["FileNode", "FileTree"]

ROOT: PurePosixPath = PurePosixPath("/")

type FileNode[T] = Node[PurePosixPath, T]
"""
A single node of a :class:`FileTree`, holding one path component.

A node carries the one component it stands for rather than a whole path, so the
path it denotes is the components along the chain of nodes leading to it. The
component is held as a :class:`~pathlib.PurePosixPath` of its own.

The root node is the exception, carrying the whole path its tree is rooted at,
so it is the one node whose key may spell more than one component.
"""


def relative_parts(
    root: PurePosixPath, path: PurePosixPath
) -> tuple[PurePosixPath, ...] | None:
    """
    Split *path* into the component keys naming it below *root*.

    An absolute *path* must lie under *root*, which it is then taken relative
    to, and a relative *path* is already taken to be relative to *root*. The
    empty tuple is returned for *root* itself: Self, which is not the same result as
    :data:`None`, so a caller must test for :data:`None` rather than for an
    empty tuple.

    Each component is returned as a :class:`~pathlib.PurePosixPath`, which is
    what the nodes of a tree are keyed by, so no component reaches a tree as a
    bare :class:`str` and fails to match the node keyed by it.

    :param root: The path the returned keys are taken relative to.
    :type root: ~pathlib.PurePosixPath
    :param path: The path to split.
    :type path: ~pathlib.PurePosixPath
    :returns: The component keys of *path* below *root*, or :data:`None` if
        *path* is absolute and does not lie under *root*.
    :rtype: tuple[~pathlib.PurePosixPath, ...] | None
    """

    if path.is_absolute():
        if not path.is_relative_to(root):
            return None

        path = path.relative_to(root)

    return tuple(PurePosixPath(part) for part in path.parts)


@dataclass(frozen=False, init=False, slots=True)
class FileTree[T]:
    """
    A payload attached to each of a set of paths, held as a rose tree.

    A file tree holds one :class:`FileNode` per path component rather than one
    per path, so the paths of a tree share the nodes of their common prefixes
    and a path is denoted by the chain of nodes leading to it. Nodes that no
    path of its own ends at carry no payload, which is how the directories
    implied by a deeper path are represented.

    A tree is rooted at a path, which the paths it holds are resolved against:
    an absolute path must lie under the root, and a relative path is taken to be
    relative to it. The root names no path of the tree itself: Self, being the path a
    path is rebuilt against rather than one a path is resolved through.

    The root is held here rather than read off :attr:`tree`, whose own root is a
    single key and so cannot spell a whole path.

    The nodes are held in a :class:`Tree <sandbox.tree.Tree>` keyed by path
    component, whose operations are available through :attr:`tree` for anything
    this class does not expose.

    Paths are resolved lexically against the keys of nodes, so no operation
    consults the filesystem or follows a symlink.

    :ivar root: The path this tree is rooted at, which the paths of this tree
        are resolved against and rebuilt from.
    :vartype root: ~pathlib.PurePosixPath
    :ivar tree: The nodes of this tree, rooted at the node the paths of this
        tree are taken relative to.
    :vartype tree: ~sandbox.tree.Tree[~pathlib.PurePosixPath, T]
    """

    root: PurePosixPath
    tree: Tree[PurePosixPath, T]

    def __init__(
        self: Self,
        root: PurePosixPath = ROOT,
        items: Iterable[tuple[PurePosixPath, T]] = (),
    ) -> None:
        """
        Construct a tree attaching the payload of each of *items* to its path.

        :param root: The path the constructed tree is rooted at, which the paths
            of *items* are resolved against. Defaults to ``/``.
        :type root: ~pathlib.PurePosixPath
        :param items: The paths of this tree, each paired with the payload to
            attach to it. Paths that name the same components are collapsed,
            with the last such path taking precedence.
        :type items: ~collections.abc.Iterable[tuple[~pathlib.PurePosixPath, T]]
        :raises ValueError: If a path of *items* is absolute and does not lie
            under *root*, whose payload would otherwise be dropped silently.
        """

        keyed: list[tuple[tuple[PurePosixPath, ...], T]] = []

        for path, value in items:
            parts: tuple[PurePosixPath, ...] | None = relative_parts(root, path)

            if parts is None:
                raise ValueError(path)

            keyed.append((parts, value))

        self.root: PurePosixPath = root
        self.tree: Tree[PurePosixPath, T] = Tree(root, keyed)

    @classmethod
    def from_tree(cls, root: PurePosixPath, tree: Tree[PurePosixPath, T]) -> Self:
        """
        Construct a tree rooted at *root* holding the nodes of *tree*.

        The nodes are taken as they are, so *tree* decides which paths carry a
        payload rather than :meth:`__init__`, and *root* is the path they are
        resolved against rather than one the nodes are checked to agree with.

        :param root: The path the constructed tree is rooted at.
        :type root: ~pathlib.PurePosixPath
        :param tree: The nodes of the tree to construct, rooted at the node its
            paths are taken relative to.
        :type tree: ~sandbox.tree.Tree[~pathlib.PurePosixPath, T]
        :returns: A tree rooted at *root* holding the nodes of *tree*.
        :rtype: Self
        """

        filetree: Self = cls.__new__(cls)
        filetree.root = root
        filetree.tree = tree

        return filetree

    def __getitem__(self: Self, path: PurePosixPath) -> T:
        """
        Return the payload this tree attaches to *path*.

        :param path: The path to resolve.
        :type path: ~pathlib.PurePosixPath
        :returns: The payload attached to *path*.
        :rtype: T
        :raises KeyError: If this tree has no node for *path*, or the node it
            has carries no payload. A *path* lying outside :attr:`root` is a
            path this tree has no node for.
        """

        parts: tuple[PurePosixPath, ...] | None = relative_parts(self.root, path)

        if parts is None:
            raise KeyError(path)

        try:
            return self.tree[parts]
        except KeyError:
            raise KeyError(path) from None

    def __contains__(self: Self, path: PurePosixPath) -> bool:
        """
        Check that this tree attaches a payload to *path*.

        A path that only a deeper path passes through is not contained in the
        tree, even though it has a node of its own, and neither is a path lying
        outside :attr:`root`.

        :param path: The path to resolve.
        :type path: ~pathlib.PurePosixPath
        :returns: :data:`True` if a payload is attached to *path*.
        :rtype: bool
        """

        parts: tuple[PurePosixPath, ...] | None = relative_parts(self.root, path)

        return parts is not None and parts in self.tree

    def __iter__(self: Self) -> Iterator[tuple[PurePosixPath, T]]:
        """
        Iterate over the paths of this tree paired with their payloads.

        Paths are yielded in pre-order, so a path is yielded before the paths
        it is a prefix of. Nodes carrying no payload are skipped.

        A path is rebuilt from the path this tree is rooted at and the component
        keys below it, so a tree rooted at an absolute path yields absolute
        paths. This holds of a tree returned by :meth:`subtree` too, whose paths
        are those of the tree it was taken from.

        :returns: The paths of this tree, each paired with its payload.
        :rtype: ~collections.abc.Iterator[tuple[~pathlib.PurePosixPath, T]]
        """

        root: PurePosixPath = self.root

        for path, value in self.tree:
            yield PurePosixPath(root, *path), value

    def paths(self: Self) -> Iterator[PurePosixPath]:
        """
        Iterate over the paths of this tree that carry a payload.

        :returns: The paths of this tree, in pre-order.
        :rtype: ~collections.abc.Iterator[~pathlib.PurePosixPath]
        """

        return (path for path, _ in self)

    def subtree(self: Self, path: PurePosixPath) -> Self | None:
        """
        Return the tree of the paths of this tree lying under *path*.

        The returned tree is rooted at *path* resolved against :attr:`root`, so
        it holds the paths it was taken at as this tree spells them rather than
        as paths relative to *path*.

        :param path: The path to root the returned tree at.
        :type path: ~pathlib.PurePosixPath
        :returns: The tree rooted at *path*, or :data:`None` if this tree has
            no node for *path*.
        :rtype: Self | None
        """

        parts: tuple[PurePosixPath, ...] | None = relative_parts(self.root, path)

        if parts is None:
            return None

        subtree: Tree[PurePosixPath, T] | None = self.tree.subtree(parts)

        if subtree is None:
            return None

        return type(self).from_tree(PurePosixPath(self.root, *parts), subtree)

    def map[S](self: Self, f: Callable[[T], S]) -> FileTree[S]:
        """
        Apply *f* to every payload of this tree, keeping its shape.

        :param f: The function to apply to each payload. It is not applied to
            the nodes that carry no payload, which are carried over as they
            are.
        :type f: ~collections.abc.Callable[[T], S]
        :returns: A tree of the same shape attaching *f* of each payload of
            this tree to its path.
        :rtype: FileTree[S]
        """

        return FileTree[S].from_tree(self.root, self.tree.map(f))

    def filter(self: Self, pred: Callable[[FileNode[T]], bool]) -> Self | None:
        """
        Drop the nodes of this tree that do not satisfy *pred*.

        A node is dropped along with every node below it, so the paths of the
        returned tree are those whose every node satisfies *pred*.

        :param pred: The predicate each node is checked against.
        :type pred: ~collections.abc.Callable[[FileNode[T]], bool]
        :returns: A tree of the nodes satisfying *pred*, or :data:`None` if the
            root of this tree does not satisfy it.
        :rtype: Self | None
        """

        subtree: Tree[PurePosixPath, T] | None = self.tree.filter(pred)

        if subtree is None:
            return None

        return type(self).from_tree(self.root, subtree)

    @override
    def __hash__(self: Self) -> int:
        """
        Return a hash of the root and the nodes of this tree.

        The nodes are hashed by the :class:`Tree <sandbox.tree.Tree>` holding
        them, which hashes the tree whole, and :attr:`root` is hashed with them
        so that trees holding the same nodes below different roots, which do not
        compare equal, do not hash alike either.

        The nodes hashed are those held at the time the hash is asked for, and
        nothing is kept between calls, so replacing :attr:`root` or :attr:`tree`
        is reported faithfully rather than leaving behind the hash of a root or
        of nodes no longer held.
        A tree must therefore not be assigned to for as long as a :class:`dict`
        or a :class:`set` holds it, which would go on filing it under the hash
        of the nodes it held when it was inserted.

        :returns: A hash of the root and the nodes of this tree.
        :rtype: int
        :raises TypeError: If a payload of this tree is unhashable.
        """

        return hash((self.root, self.tree))

    @override
    def __str__(self: Self) -> str:
        """
        Render this tree as the keys of its nodes, one node to a line.

        The nodes are rendered as :attr:`tree` holds them, so the first line is
        the key of the root node rather than :attr:`root`. For a tree returned
        by :meth:`subtree` those differ, the root node being keyed by the last
        component of the path the tree is rooted at.

        :returns: An indented rendering of the nodes of this tree.
        :rtype: str
        """

        return str(self.tree)
