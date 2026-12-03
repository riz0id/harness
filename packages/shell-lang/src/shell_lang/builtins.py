import os
import stat
from collections.abc import Callable
from pathlib import Path

from sandbox import Access, Sandbox

from shell_lang.errors import InvalidArguments

__all__: list[str] = ["bracket", "test"]

NOT: str = "!"
CLOSE: str = "]"
TEST: str = "test"
BRACKET: str = "["

STRING_TESTS: dict[str, Callable[[str], bool]] = {
    "-n": lambda text: len(text) > 0,
    "-z": lambda text: len(text) == 0,
}
STRING_COMPARISONS: dict[str, Callable[[str, str], bool]] = {
    "=": lambda left, right: left == right,
    "!=": lambda left, right: left != right,
}
INTEGER_COMPARISONS: dict[str, Callable[[int, int], bool]] = {
    "-eq": lambda left, right: left == right,
    "-ne": lambda left, right: left != right,
    "-lt": lambda left, right: left < right,
    "-le": lambda left, right: left <= right,
    "-gt": lambda left, right: left > right,
    "-ge": lambda left, right: left >= right,
}
MODE_TESTS: dict[str, Callable[[int], bool]] = {
    "-e": lambda mode: True,
    "-f": stat.S_ISREG,
    "-d": stat.S_ISDIR,
    "-p": stat.S_ISFIFO,
    "-S": stat.S_ISSOCK,
    "-b": stat.S_ISBLK,
    "-c": stat.S_ISCHR,
}
LINK_TESTS: frozenset[str] = frozenset({"-h", "-L"})
ACCESS_TESTS: dict[str, tuple[Access, int]] = {
    "-r": (Access.READ, os.R_OK),
    "-w": (Access.WRITE, os.W_OK),
    "-x": (Access.EXECUTE, os.X_OK),
}
SIZE_TEST: str = "-s"
FILE_TESTS: frozenset[str] = frozenset(
    {*MODE_TESTS, *LINK_TESTS, *ACCESS_TESTS, SIZE_TEST}
)


def file_test(sandbox: Sandbox, operator: str, operand: str) -> bool:
    path: Path = Path(operand)

    try:
        resolved: Path = sandbox.check(path, Access.READ)
    except PermissionError, FileNotFoundError:
        return False

    try:
        if operator in LINK_TESTS:
            return stat.S_ISLNK((sandbox.root / path).lstat().st_mode)

        if operator in ACCESS_TESTS:
            right, mode = ACCESS_TESTS[operator]
            return (
                resolved.exists()
                and sandbox.allows(resolved, right)
                and os.access(resolved, mode)
            )

        if operator == SIZE_TEST:
            return resolved.stat().st_size > 0

        return MODE_TESTS[operator](resolved.stat().st_mode)
    except OSError:
        return False


def integer(command: str, text: str) -> int:
    try:
        return int(text.strip())
    except ValueError:
        raise InvalidArguments(
            command=command, message=f"{text}: integer expression expected"
        )


def unary(sandbox: Sandbox, command: str, operator: str, operand: str) -> bool:
    if operator in STRING_TESTS:
        return STRING_TESTS[operator](operand)

    if operator in FILE_TESTS:
        return file_test(sandbox, operator, operand)

    raise InvalidArguments(
        command=command, message=f"{operator}: unary operator expected"
    )


def binary(command: str, left: str, operator: str, right: str) -> bool | None:
    if operator in STRING_COMPARISONS:
        return STRING_COMPARISONS[operator](left, right)

    if operator in INTEGER_COMPARISONS:
        return INTEGER_COMPARISONS[operator](
            integer(command, left), integer(command, right)
        )

    return None


def evaluate(sandbox: Sandbox, command: str, arguments: list[str]) -> bool:
    match arguments:
        case []:
            return False
        case [operand]:
            return len(operand) > 0
        case [first, operand] if first == NOT:
            return len(operand) == 0
        case [operator, operand]:
            return unary(sandbox, command, operator, operand)
        case [left, operator, right]:
            compared: bool | None = binary(command, left, operator, right)

            if compared is not None:
                return compared

            if left == NOT:
                return not evaluate(sandbox, command, [operator, right])

            raise InvalidArguments(
                command=command, message=f"{operator}: binary operator expected"
            )
        case [first, *rest] if first == NOT and len(rest) == 3:
            return not evaluate(sandbox, command, rest)
        case _:
            raise InvalidArguments(command=command, message="too many arguments")


def test(sandbox: Sandbox, arguments: list[str]) -> bool:
    """
    Evaluate the arguments of ``test`` as POSIX describes, by their number.

    No arguments are false, and one is true if it is not empty. Two are ``!``
    and an operand, or a unary operator and its operand. Three are a binary
    operator between two operands, or ``!`` and two arguments. Four are ``!``
    and three arguments. The unary operators are ``-n`` and ``-z`` on strings,
    and ``-e``, ``-f``, ``-d``, ``-s``, ``-p``, ``-S``, ``-b``, ``-c``,
    ``-r``, ``-w``, ``-x``, ``-h`` and ``-L`` on files. The binary operators
    are ``=`` and ``!=`` on strings and ``-eq``, ``-ne``, ``-lt``, ``-le``,
    ``-gt`` and ``-ge`` on integers.

    A file operator is false for a path that *sandbox* does not grant read
    access to. ``-w`` and ``-x`` also need write and execute access from
    *sandbox*, as well as from the operating system.

    :param sandbox: The sandbox that file operands are checked against.
    :type sandbox: ~sandbox.Sandbox
    :param arguments: The arguments, not including the command name.
    :type arguments: list[str]
    :returns: Whether the expression holds.
    :rtype: bool
    :raises InvalidArguments: If the arguments are not an expression, or an
        integer operator has an operand that is not an integer.
    """

    return evaluate(sandbox, TEST, arguments)


def bracket(sandbox: Sandbox, arguments: list[str]) -> bool:
    """
    Evaluate the arguments of ``[``, which are those of :func:`test` followed
    by ``]``.

    :param sandbox: The sandbox that file operands are checked against.
    :type sandbox: ~sandbox.Sandbox
    :param arguments: The arguments, not including the command name.
    :type arguments: list[str]
    :returns: Whether the expression holds.
    :rtype: bool
    :raises InvalidArguments: If the last argument is not ``]``, or
        :func:`test` raises it for the others.
    """

    if len(arguments) == 0 or arguments[-1] != CLOSE:
        raise InvalidArguments(command=BRACKET, message="missing ]")

    return evaluate(sandbox, BRACKET, arguments[:-1])
