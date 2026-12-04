from dataclasses import dataclass

from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat
from sandbox import Sandbox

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
    """

    sandbox: Sandbox
    commands: dict[str, type[Command]]
    variables: dict[str, str]
    status: int = 0
