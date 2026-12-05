from dataclasses import dataclass
from uuid import UUID

from shell_lang.errors import InvalidArguments

__all__: list[str] = ["CommandFinished", "CommandRefused", "CommandStarted", "Event"]


@dataclass
class CommandEvent:
    """
    The base class for events related to commands.

    :ivar uuid: The identifier of this invocation of the command. Its
    :class:`CommandStarted` event has the same identifier.
    :vartype uuid: ~uuid.UUID
    :ivar name: The name the command was run by.
    :vartype name: str
    """

    uuid: UUID
    name: str


@dataclass
class CommandStarted(CommandEvent):
    """
    A command passed its checks, and its process is about to start.

    :ivar uuid: The identifier of this invocation of the command. Its
        :class:`CommandFinished` event has the same identifier.
    :vartype uuid: ~uuid.UUID
    :ivar name: The name the command was run by.
    :vartype name: str
    :ivar arguments: The words given to the command, not including its name.
    :vartype arguments: list[str]
    """

    arguments: list[str]


@dataclass
class CommandFinished(CommandEvent):
    """
    The process of a command has ended.

    :ivar uuid: The identifier of this invocation of the command. Its
        :class:`CommandStarted` event has the same identifier.
    :vartype uuid: ~uuid.UUID
    :ivar name: The name the command was run by.
    :vartype name: str
    :ivar status: The exit status of the process.
    :vartype status: int
    """

    status: int


@dataclass
class CommandRefused(CommandEvent):
    """
    A command was refused before its process started.

    :ivar uuid: The identifier of the refused invocation of the command.
    :vartype uuid: ~uuid.UUID
    :ivar name: The name the command was run by.
    :vartype name: str
    :ivar error: The error that refused the command.
    :vartype error: ~shell_lang.errors.InvalidArguments | PermissionError
    """

    error: InvalidArguments | PermissionError


type Event = CommandEvent
