from bashlex import ast as ast
from bashlex import errors as errors
from bashlex.ast import node

def parsesingle(
    s: str, strictmode: bool = True, expansionlimit: int | None = None
) -> node | str | None: ...
