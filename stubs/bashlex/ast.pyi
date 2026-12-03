import builtins
from typing import Self

class node:
    kind: str
    pos: tuple[int, int]
    parts: builtins.list[node]
    op: str
    pipe: str
    type: str
    input: int | str | None
    output: node | int | str
    heredoc: node | None
    word: str
    redirects: builtins.list[node]
    list: builtins.list[node]

class posshifter:
    def __init__(self: Self, count: int) -> None: ...
    def visit(self: Self, n: node) -> None: ...
