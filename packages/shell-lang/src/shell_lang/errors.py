from dataclasses import dataclass
from typing import Self, override

__all__: list[str] = ["InvalidArguments", "InvalidSyntax", "Unsupported"]


@dataclass(kw_only=True)
class InvalidArguments(Exception):
    """
    The arguments of a command are not ones the command accepts.

    :ivar source: The source that was parsed.
    :vartype source: str
    :ivar position: The offset in :attr:`source` at which the command starts.
    :vartype position: int
    :ivar command: The name of the command.
    :vartype command: str
    :ivar message: A description of what is wrong with the arguments.
    :vartype message: str
    """

    source: str
    position: int
    command: str
    message: str

    @override
    def __str__(self: Self) -> str:
        return f"{self.command}: {self.message}"


@dataclass(kw_only=True)
class InvalidSyntax(Exception):
    """
    The source is not valid shell syntax.

    :ivar source: The source that was parsed.
    :vartype source: str
    :ivar position: The offset in :attr:`source` at which the syntax is invalid.
    :vartype position: int
    """

    source: str
    position: int

    @override
    def __str__(self: Self) -> str:
        return f"invalid syntax at offset {self.position}"


@dataclass(kw_only=True)
class Unsupported(Exception):
    """
    The source uses a construct of the shell language that is not supported.

    :ivar source: The source that was parsed.
    :vartype source: str
    :ivar position: The offset in :attr:`source` at which the construct starts,
        or :data:`None` if it is not known.
    :vartype position: int | None
    :ivar construct: A description of the construct.
    :vartype construct: str
    """

    source: str
    position: int | None
    construct: str

    @override
    def __str__(self: Self) -> str:
        if self.position is None:
            return f"{self.construct} is not supported"
        else:
            return f"{self.construct} at offset {self.position} is not supported"
