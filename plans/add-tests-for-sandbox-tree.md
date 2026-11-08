# Property tests for `sandbox.tree`

## Context

`packages/sandbox/` has no tests at all — both `test/` and `tests/` are empty, and
`hypothesis>=6` is already a dev dependency of the package but unused.

`tree.py` is the substrate the rest of the package is built on: `filetree.py` is a
thin path-level coercion over it, and both carry long docstrings making precise
claims about lookup, pre-order iteration, `map`/`filter` behaviour, and
`__eq__`/`__hash__`. Those claims are the specification, and nothing currently
checks them.

`Tree[K, V]` is a finite map with structure — it is isomorphic to
`(root_key, dict[tuple[K, ...], V])` — so a single abstraction function
(`dict(iter(t))`) turns nearly every method into one commuting square against a
plain `dict`. That is what makes property testing the right tool here rather than
unit testing: roughly 30 properties cover the prefix-sharing, sibling-collision,
and payload-free-node states that hand-written examples essentially never reach.

The properties are written to state the contract **as the docstrings claim it**.
Three of them are expected to fail against the code as it stands (confirmed by
running them against the current implementation):

- Sibling order leaks into equality. Child order comes from `dict` insertion
  order in `unfold_node` (`tree.py:66`) and `FrozenTree.__eq__` compares children
  positionally, so two trees with identical models compare unequal and hash
  differently — contradicting `tree.py:313`.
- `None` is unrepresentable as a payload. `Node.value is None` doubles as the
  "no payload" sentinel (`tree.py:36`), so a path carrying `None` vanishes from
  `__iter__`, `__contains__`, and `__getitem__`.
- Consequently `map` is not a functor: `t.map(lambda _: None)` silently deletes
  every path, breaking the identity/composition laws for None-returning functions.

No source behaviour is changed to accommodate them. Deciding what to do about
those three is a separate call to make once the suite is in place and red.

## Changes

### 1. `packages/sandbox/src/sandbox/tree.py` — export the two helpers

Widen `__all__` (`tree.py:7`) to cover the module-level functions so they can be
addressed as public API and tested directly:

```python
__all__: list[str] = ["Node", "Tree", "locate_subtree", "unfold_node"]
```

This is the only change to the source.

### 2. `packages/sandbox/test/test_tree.py` — new, the whole suite

One self-contained file. Strategies live at module top so the later `filetree`
and `Sandbox` suites can import them.

**Strategies.** The decisive choice is a *tiny key alphabet*: random distinct keys
never share prefixes, so without this the suite would never exercise node sharing,
sibling collisions, or payload-free intermediate nodes — the only states worth
testing.

```python
KEYS   = st.sampled_from("abc")
PATHS  = st.lists(KEYS, max_size=4).map(tuple)
VALUES = st.integers(min_value=0, max_value=9)
MODELS = st.dictionaries(PATHS, VALUES, max_size=8)
ROOTS  = st.sampled_from(["/", "root"])
```

Generate the **model** and derive the tree from it (`Tree(root, model.items())`),
never the reverse. Do not generate raw `FrozenTree`s into `from_subtree` — it
accepts ill-formed nodes (duplicate sibling keys, which `locate_subtree` resolves
by first match) that the model cannot express.

`map` arguments and `filter` predicates are drawn, not hardcoded:

- functions from `st.sampled_from` over a handful of named `int -> int` callables,
  so failure output stays readable and shrinks well;
- predicates built from a drawn `frozenset` of kept keys
  (`lambda node: node.key in kept`), which keeps the expected result computable
  in the model.

**Two isolation decisions**, so that one defect produces one red test instead of
fifteen:

- Every structural law uses **model equality** (`dict(iter(t)) == dict(iter(u))`)
  as its equivalence relation. `==` and `hash` appear only in the properties
  dedicated to them, so the sibling-order defect lands on exactly those.
- `VALUES` excludes `None`, and the None-payload contract gets two dedicated
  properties of its own (`OPTIONAL_VALUES = VALUES | st.none()`, and a
  `map`-to-`None` law) rather than poisoning every other law.

**Properties**, grouped by the method each pins down:

*Construction and iteration* — `root` returns the key constructed with; model
round-trip `dict(t) == model`; duplicate paths collapse last-wins; pre-order means
a path is yielded before every path it is a strict prefix of; `paths()` agrees
with `__iter__` keys in order.

*Lookup* — `p in t` iff `p in model`, and `t[p] == model[p]`; a path drawn from
the *strict prefixes* of model paths raises `KeyError(p)` even though it has a
node, as does an off-tree path; and (expected red) a payload is retrievable
whatever its value, drawn from `OPTIONAL_VALUES`.

*`map`* — identity; composition; pointwise agreement with
`{p: f(v) for p, v in model.items()}`; node keys and their order are unchanged;
and (expected red) mapping every payload to `None` keeps the tree's paths.

*`filter`* — survivors are exactly the paths all of whose nodes satisfy the
predicate; `filter`ing on a true predicate is the identity; idempotent;
`filter(p) ∘ filter(q)` equals `filter(p ∧ q)`; returns `None` iff the *root* node
fails the predicate, which is the asymmetry worth pinning — the root node lies on
no path of the tree.

*`subtree`* — `subtree(())` is the identity; paths are exactly
`{q[len(p):] for q in model if q[:len(p)] == p}`, including `()` when a payload
sits exactly at `p`; `subtree(p).root == p[-1]`; composition
`t.subtree(p + q) ≡ t.subtree(p).subtree(q)` with `None` propagating; returns
`None` iff no node exists for `p`.

*`__eq__` / `__hash__`* — same items in the same order give equal trees and equal
hashes; (expected red) equal models give equal trees and equal hashes, drawn as a
permutation of one item list; a `list` payload raises `TypeError` on `hash`.

*`__str__`* — one line per node, and the first line names the root key rather
than any path.

*`unfold_node`* — the returned node takes `items[()]` and nothing else; children
are keyed by the distinct heads of the non-empty paths in first-seen order; every
non-empty path lands under exactly one child with its head stripped.

*`locate_subtree`* — `()` locates the tree itself; a path of node keys locates the
node it names; an off-tree path returns `None`; and it agrees with
`Tree.subtree` on when a node exists.
