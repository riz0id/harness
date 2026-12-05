from collections.abc import Callable
from dataclasses import dataclass, field

from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat
from sandbox import Sandbox

from shell_lang.events import Event

__all__: list[str] = ["COMMANDS", "Command", "Runtime"]

type Command = Cat | Chmod | Cp | Grep | Ls | Mv | Rg | Stat

COMMANDS: dict[str, type[Command]] = {
    "cat": Cat,
    "chmod": Chmod,
    "cp": Cp,
    "grep": Grep,
    "ls": Ls,
    "mv": Mv,
    "rg": Rg,
    "stat": Stat,
}


@dataclass
class Runtime:
    """
    The state that programs are run with.

    :ivar sandbox: The sandbox that every path a program names is checked
        against. Programs run in its root.
    :vartype sandbox: ~sandbox.Sandbox
    :ivar commands: The commands that may be run, by name. A program for each
        is found on the search path of the host, not of :attr:`variables`.
    :vartype commands: dict[str, type[Command]]
    :ivar variables: The variables that expansions read. A program is given as
        its environment only the assignments written before its name.
    :vartype variables: dict[str, str]
    :ivar status: The exit status of the last pipeline run, which ``$?``
        expands to.
    :vartype status: int
    :ivar listeners: The functions called with each event as a program runs.
    :vartype listeners: list[Callable[[~shell_lang.events.Event], None]]
    """

    sandbox: Sandbox
    commands: dict[str, type[Command]]
    variables: dict[str, str]
    status: int = 0
    listeners: list[Callable[[Event], None]] = field(default_factory=list)
