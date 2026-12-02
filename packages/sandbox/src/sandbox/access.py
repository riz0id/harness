import os
import sys

from sandbox.spec import Access

__all__: list[str] = ["access_code"]


def access_code(access: Access) -> int | None:
    """
    Return the access-mode flag that opens a file with the rights in *access*.

    The flag is :data:`os.O_RDWR` if *access* includes
    :attr:`Access.WRITE <sandbox.spec.Access.WRITE>`, which implies
    :attr:`Access.READ <sandbox.spec.Access.READ>`, :data:`os.O_RDONLY` if it
    includes READ but not WRITE, and otherwise, if it includes
    :attr:`Access.EXECUTE <sandbox.spec.Access.EXECUTE>`, a flag that opens the
    file without reading or writing it: :data:`os.O_EXEC` on macOS and
    :data:`os.O_PATH` elsewhere.

    :param access: The rights to open a file with.
    :type access: ~sandbox.spec.Access
    :returns: The flag to pass to :func:`os.open`, or :data:`None` if *access*
        includes no right a file can be opened with. :data:`os.O_RDONLY` is
        ``0``, so the result must be compared against :data:`None` rather than
        tested for truth.
    :rtype: int | None
    """

    if Access.WRITE in access:
        return os.O_RDWR

    if Access.READ in access:
        return os.O_RDONLY

    if Access.EXECUTE in access:
        return os.O_EXEC if sys.platform == "darwin" else os.O_PATH

    return None
