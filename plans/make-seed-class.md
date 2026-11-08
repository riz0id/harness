# Make `Seed` a generic dataclass

## Context

`ty` reports `invalid-argument-type` at `packages/sandbox/src/sandbox/tree.py:149`, where `unfold_node` is passed to `FrozenTree.unfold`. With `Seed` as a tuple alias, ty solves `unfold`'s `S` as a union that leaves one of `K` and `V` unsolved in each branch, so the seed is rejected.

Making `Seed` a generic dataclass lets `unfold_node` be passed directly, with no wrapper, cast or suppression. Specializing `FrozenTree` gives the result the type `FrozenTree[Node[K, V], Node[K, V]]` instead of `FrozenTree[Unknown, Unknown]`.

## Changes

### `packages/sandbox/src/sandbox/tree.py`

1. Add `"Seed"` to `__all__`, since it is now a named class in the signature of the exported `unfold_node`.

2. Remove the alias at line 15:

   ```python
   type Seed[K: Hashable, V] = tuple[K, Mapping[Path[K], V]]
   ```

3. Add this class directly after `Node`:

   ```python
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
   ```

4. Rewrite the body of `unfold_node` to read the seed's fields. The signature keeps the same spelling, now referring to the class:

   ```python
   groups: dict[K, dict[Path[K], V]] = {}

   for path, value in seed.items.items():
       if path:
           groups.setdefault(path[0], {})[path[1:]] = value

   children: list[Seed[K, V]] = [Seed(head, group) for head, group in groups.items()]

   return Node(key=seed.key, value=seed.items.get(())), children
   ```

5. Reword the `unfold_node` docstring so it refers to :class:`Seed` and its fields instead of describing a seed as a pairing. Behaviour is unchanged, so the description of grouping and ordering stays. Update the `:param seed:` text to match.

6. In `Tree.__init__`, replace the `seed` local and the `unfold` call:

   ```python
   keyed: dict[Path[K], V] = dict(items)

   self.tree: Subtree[K, V] = FrozenTree[Node[K, V], Node[K, V]].unfold(
       unfold_node, Seed(root, keyed)
   )
   ```
