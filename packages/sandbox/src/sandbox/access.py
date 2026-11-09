import enum

__all__: list[str] = ["Access"]


class Access(enum.Flag):
    """
    The access rights that a sandbox grants for a file path.

    :cvar NONE: No permissions are granted for this file path. Being the empty
        set of rights, it is contained in every other value and contributes
        nothing when combined with one.
    :cvar READ: Permission to read the contents of this file path.
    :cvar WRITE: Permission to modify the contents of this file path.
    :cvar EXECUTE: Permission to execute this file path.
    """

    NONE = 0
    READ = enum.auto()
    WRITE = enum.auto()
    EXECUTE = enum.auto()
