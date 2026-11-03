import enum

__all__: list[str] = ["Access"]


class Access(enum.Flag):
    """
    The access rights that a sandbox grants for a file path.

    :cvar UNSPECIFIED: No permissions are specified for this file path. This is
        the absence of any statement about a path rather than a decision about
        it. Being the empty set of rights, it is contained in every other value
        and contributes nothing when combined with one.
    :cvar RESTRICTED: No permissions are granted for this file path. Unlike
        :attr:`UNSPECIFIED`, this is an explicit denial: a right of its own
        that no other right implies, so it is present only when a sandbox
        entry states it.
    :cvar READ: Permission to read the contents of this file path.
    :cvar WRITE: Permission to modify the contents of this file path.
    :cvar EXECUTE: Permission to execute this file path.
    """

    UNSPECIFIED = 0
    RESTRICTED = enum.auto()
    READ = enum.auto()
    WRITE = enum.auto()
    EXECUTE = enum.auto()
