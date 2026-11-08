from collections.abc import Callable
from typing import NamedTuple, cast

import pytest
from hypothesis import given
from hypothesis import strategies as st
from rosetree.tree import FrozenTree
from sandbox.tree import Node, Tree

type Path = tuple[int, ...]

type Item = tuple[Path, int]

type Named = tuple[int, list[Item]]

type Subtree = FrozenTree[Node[int, int], Node[int, int]]

MAX_DEPTH: int = 4
MAX_WIDTH: int = 3
DOMAIN_SIZE: int = 2**32


def uniform(size: int) -> st.SearchStrategy[int]:
    return st.randoms(use_true_random=True).map(lambda rng: rng.randrange(size))


KEYS: st.SearchStrategy[int] = uniform(DOMAIN_SIZE)
VALUES: st.SearchStrategy[int] = uniform(DOMAIN_SIZE)
OPTIONAL_VALUES: st.SearchStrategy[int | None] = VALUES | st.none()
PATHS: st.SearchStrategy[Path] = cast(
    st.SearchStrategy[Path], st.lists(KEYS, max_size=MAX_DEPTH + 1).map(tuple)
)


def payload_function(value: int) -> int:
    return value


def node_predicate(node: Node[int, int]) -> bool:
    return True


MAPS: st.SearchStrategy[Callable[[int], int]] = st.functions(
    like=payload_function, returns=VALUES, pure=True
)
PREDICATES: st.SearchStrategy[Callable[[Node[int, int]], bool]] = st.functions(
    like=node_predicate, returns=st.booleans(), pure=True
)


def subtrees(depth: int) -> st.SearchStrategy[Subtree]:
    children: st.SearchStrategy[list[Subtree]] = (
        st.just([])
        if depth == 0
        else st.lists(
            subtrees(depth - 1),
            max_size=MAX_WIDTH,
            unique_by=lambda child: child.node.key,
        )
    )

    return st.builds(FrozenTree, st.builds(Node, KEYS, OPTIONAL_VALUES), children)


TREES: st.SearchStrategy[Tree[int, int]] = subtrees(MAX_DEPTH).map(
    Tree[int, int].from_subtree
)


def items_of(tree: Tree[int, int]) -> st.SearchStrategy[list[Item]]:
    held: list[Item] = list(tree)
    overwrites: st.SearchStrategy[list[Item]] = (
        st.lists(
            st.tuples(st.sampled_from([path for path, _ in held]), VALUES),
            max_size=MAX_WIDTH,
        )
        if held
        else st.just([])
    )

    return overwrites.flatmap(lambda extra: st.permutations(held + extra))


ITEMS: st.SearchStrategy[list[Item]] = TREES.flatmap(items_of)

COMPARED: st.SearchStrategy[tuple[Named, Named]] = st.tuples(KEYS, ITEMS).flatmap(
    lambda left: st.tuples(
        st.just(left),
        st.permutations(left[1]).map(lambda items: (left[0], items))
        | st.tuples(KEYS, ITEMS),
    )
)


class Model(NamedTuple):
    root: int
    nodes: tuple[tuple[Path, int | None], ...]


def denote(tree: Tree[int, int]) -> Model:
    return Model(
        tree.root,
        tuple(
            (tuple(node.key for node in chain[1:]), chain[-1].value)
            for chain in tree.tree.iter_paths()
        ),
    )


def denote_optional(tree: Tree[int, int] | None) -> Model | None:
    return None if tree is None else denote(tree)


def probes(model: Model, suffix: Path) -> list[Path]:
    held: list[Path] = [path for path, _ in model.nodes]

    return [*held, *(path + suffix for path in held)]


def closure(payloads: dict[Path, int]) -> dict[Path, int | None]:
    return {
        path[:depth]: payloads.get(path[:depth])
        for path in (*payloads, ())
        for depth in range(len(path) + 1)
    }


def map_model(f: Callable[[int], int], model: Model) -> Model:
    return Model(
        model.root,
        tuple(
            (path, None if value is None else f(value)) for path, value in model.nodes
        ),
    )


def filter_model(pred: Callable[[Node[int, int]], bool], model: Model) -> Model | None:
    table: dict[Path, int | None] = dict(model.nodes)

    def holds(path: Path) -> bool:
        return pred(Node(path[-1] if path else model.root, table[path]))

    if not holds(()):
        return None

    return Model(
        model.root,
        tuple(
            (path, value)
            for path, value in model.nodes
            if all(holds(path[:depth]) for depth in range(len(path) + 1))
        ),
    )


def subtree_model(path: Path, model: Model) -> Model | None:
    if path not in dict(model.nodes):
        return None

    return Model(
        path[-1] if path else model.root,
        tuple(
            (held[len(path) :], value)
            for held, value in model.nodes
            if held[: len(path)] == path
        ),
    )


@given(root=KEYS, items=ITEMS)
def test_construction_denotes_the_prefix_closure(root: int, items: list[Item]) -> None:
    model: Model = denote(Tree(root, items))
    table: dict[Path, int | None] = dict(model.nodes)

    assert model.root == root
    assert table == closure(dict(items))
    assert len(table) == len(model.nodes)


@given(tree=TREES, suffix=PATHS)
def test_lookup_agrees_with_the_model(tree: Tree[int, int], suffix: Path) -> None:
    model: Model = denote(tree)
    table: dict[Path, int | None] = dict(model.nodes)

    for path in probes(model, suffix):
        value: int | None = table.get(path)

        if value is not None:
            assert path in tree
            assert tree[path] == value
        else:
            assert path not in tree

            with pytest.raises(KeyError) as excinfo:
                tree[path]

            assert excinfo.value.args == (path,)


@given(tree=TREES)
def test_iteration_enumerates_the_payloads_in_pre_order(tree: Tree[int, int]) -> None:
    entries: list[tuple[Path, int]] = list(tree)
    paths: list[Path] = [path for path, _ in entries]
    expected: dict[Path, int | None] = {
        path: value for path, value in denote(tree).nodes if value is not None
    }

    assert dict(entries) == expected
    assert len(entries) == len(expected)
    assert list(tree.paths()) == paths

    for index, earlier in enumerate(paths):
        for later in paths[index + 1 :]:
            assert later != earlier[: len(later)]


@given(tree=TREES, f=MAPS)
def test_map_commutes_with_the_model(
    tree: Tree[int, int], f: Callable[[int], int]
) -> None:
    assert denote(tree.map(f)) == map_model(f, denote(tree))


@given(tree=TREES, pred=PREDICATES)
def test_filter_commutes_with_the_model(
    tree: Tree[int, int], pred: Callable[[Node[int, int]], bool]
) -> None:
    assert denote_optional(tree.filter(pred)) == filter_model(pred, denote(tree))


@given(tree=TREES, suffix=PATHS)
def test_subtree_commutes_with_the_model(tree: Tree[int, int], suffix: Path) -> None:
    model: Model = denote(tree)

    for path in probes(model, suffix):
        assert denote_optional(tree.subtree(path)) == subtree_model(path, model)


@given(compared=COMPARED)
def test_equality_is_the_kernel_of_the_model(compared: tuple[Named, Named]) -> None:
    left: Tree[int, int] = Tree(*compared[0])
    right: Tree[int, int] = Tree(*compared[1])

    assert (left == right) == (denote(left) == denote(right))

    if left == right:
        assert hash(left) == hash(right)


@given(tree=TREES)
def test_every_value_is_a_payload(tree: Tree[int, int]) -> None:
    items: tuple[tuple[Path, int | None], ...] = denote(tree).nodes

    assert dict(Tree(tree.root, items)) == {
        path: value for path, value in items if value is not None
    }
