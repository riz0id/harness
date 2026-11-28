from dataclasses import dataclass

from lark import Token, Tree


@dataclass(eq=False)
class Scope:
    id: int


type ScopeSet = frozenset[Scope]


@dataclass
class Binding:
    name: str
    scopes: ScopeSet
    node: Tree[Token] | Token


class AmbiguousBindingError(Exception):
    pass


def resolve(
    name: str, reference: ScopeSet, bindings: list[Binding]
) -> Binding | None:
    candidates: list[Binding] = [
        binding
        for binding in bindings
        if binding.name == name and binding.scopes <= reference
    ]
    maximal: list[Binding] = [
        candidate
        for candidate in candidates
        if not any(candidate.scopes < other.scopes for other in candidates)
    ]
    if not maximal:
        return None
    if len(maximal) > 1:
        raise AmbiguousBindingError(name)
    return maximal[0]
