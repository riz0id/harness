import enum
import os
import sys

__all__: list[str] = ["Access"]


class Access(enum.Flag):
    """
    The access rights that a sandbox grants for a file path.

    :cvar NONE: No permissions are granted for this file path. Being the empty
        set of rights, it is contained in every other value and contributes
        nothing when combined with one.
    :cvar READ: Permission to read the contents of this file path.
    :cvar WRITE: Permission to modify the contents of this file path. It
        implies :attr:`READ`.
    :cvar EXECUTE: Permission to execute this file path.
    """

    NONE = 0
    READ = enum.auto()
    WRITE = enum.auto()
    EXECUTE = enum.auto()


def access_code(access: Access) -> int | None:
    """
    Return the access-mode flag that opens a file with the rights in *access*.

    The flag is :data:`os.O_RDWR` if *access* includes both
    :attr:`Access.READ <sandbox.access.Access.READ>` and
    :attr:`Access.WRITE <sandbox.access.Access.WRITE>`, :data:`os.O_WRONLY` or
    :data:`os.O_RDONLY` if it includes only one of them, and otherwise, if it
    includes :attr:`Access.EXECUTE <sandbox.access.Access.EXECUTE>`, a flag
    that opens the file without reading or writing it: :data:`os.O_EXEC` on
    macOS and :data:`os.O_PATH` elsewhere.

    :param access: The rights to open a file with.
    :type access: ~sandbox.access.Access
    :returns: The flag to pass to :func:`os.open`, or :data:`None` if *access*
        includes no right a file can be opened with. :data:`os.O_RDONLY` is
        ``0``, so the result must be compared against :data:`None` rather than
        tested for truth.
    :rtype: int | None
    """

    # `os.O_RDWR` opens the file for both reading and writing.
    if Access.READ | Access.WRITE in access:
        return os.O_RDWR

    # `os.O_WRONLY` opens the file for writing only.
    if Access.WRITE in access:
        return os.O_WRONLY

    # `os.O_RDONLY` opens the file for reading only. Its value is `0`.
    if Access.READ in access:
        return os.O_RDONLY

    # `os.O_EXEC` (macOS) opens the file for execution only. Linux has no such
    # flag, so `os.O_PATH` is used instead: it yields a descriptor that refers
    # to the file without allowing it to be read or written.
    if Access.EXECUTE in access:
        return os.O_EXEC if sys.platform == "darwin" else os.O_PATH

    return None
