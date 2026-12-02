# Generated from TypeSpec. Do not edit.

from enum import Flag


class Access(Flag):
    """The access rights that a sandbox grants for a file path."""

    NONE = 0
    """No permissions are granted for this file path. Being the empty set of rights, it is contained in every other value and contributes nothing when combined with one."""
    READ = 1
    """Permission to read the contents of this file path."""
    WRITE = 3
    """Permission to modify the contents of this file path. It implies `READ`."""
    EXECUTE = 4
    """Permission to execute this file path."""
