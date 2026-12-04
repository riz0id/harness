import tempfile
import time
from typing import IO, Self, override

import shell_lang
from sandbox import Sandbox
from shell_lang import (
    COMMANDS,
    DeadlineExceeded,
    InvalidArguments,
    InvalidSyntax,
    Program,
    Runtime,
    UnknownCommand,
    UnsetVariable,
    Unsupported,
)

import tool_io.spec.tools.terminal as Spec
from tool_io.spec.tools.terminal.run import RunInput, RunResult, ShellError, TimedOut
from tool_io.tools import MAX_CHARACTERS

__all__: list[str] = ["Terminal"]

MAX_BYTES: int = 4 * MAX_CHARACTERS


def read(file: IO[bytes]) -> tuple[str, bool]:
    file.seek(0)
    raw: bytes = file.read(MAX_BYTES + 1)
    text: str = raw.decode("utf-8", errors="replace")
    truncated: bool = len(raw) > MAX_BYTES or len(text) > MAX_CHARACTERS

    return text[:MAX_CHARACTERS], truncated


class Terminal(Spec.Terminal):
    """
    Run shell source in the root of :attr:`sandbox`, with one
    :class:`~shell_lang.runtime.Runtime` kept across calls.

    :ivar sandbox: The sandbox every path the source names is checked against.
    :vartype sandbox: ~sandbox.Sandbox
    :ivar runtime: The runtime every call runs with, which starts with no
        variables.
    :vartype runtime: ~shell_lang.runtime.Runtime
    """

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox
        self.runtime: Runtime = Runtime(
            sandbox=sandbox, commands=COMMANDS, variables={}
        )

    @override
    def run(self: Self, arguments: RunInput) -> RunResult:
        """
        Run shell source to completion in the root of :attr:`sandbox`.

        The source is parsed by :func:`shell_lang.parse` and run by
        :func:`shell_lang.run` with :attr:`runtime`, so variables it sets are
        kept for later calls. Output that is not valid UTF-8 text is decoded
        with replacement characters.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.terminal.run.RunInput
        :returns: The exit status of the last pipeline run and the output.
        :rtype: ~tool_io.spec.tools.terminal.run.RunResult
        :raises ShellError: If the source is not valid in the supported
            language, names an unknown command, gives a command arguments it
            does not accept, or refers to a variable that is not set.
        :raises PermissionError: If the sandbox does not grant the access a
            command or a redirection needs to one of its paths.
        :raises FileNotFoundError: If the program of a command is not on the
            search path, or a redirection names a path that is not a regular
            file.
        :raises TimedOut: If the source does not finish within the timeout.
        """

        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            try:
                program: Program = shell_lang.parse(arguments.source)
                status: int = shell_lang.run(
                    self.runtime,
                    program,
                    stdout.fileno(),
                    stderr.fileno(),
                    time.monotonic() + arguments.timeout,
                )
            except (
                InvalidSyntax,
                Unsupported,
                InvalidArguments,
                UnknownCommand,
                UnsetVariable,
            ) as error:
                raise ShellError(message=str(error))
            except DeadlineExceeded:
                stdout_text, stdout_truncated = read(stdout)
                stderr_text, stderr_truncated = read(stderr)

                raise TimedOut(
                    timeout=arguments.timeout,
                    stdout=stdout_text,
                    stdout_truncated=stdout_truncated,
                    stderr=stderr_text,
                    stderr_truncated=stderr_truncated,
                )

            stdout_text, stdout_truncated = read(stdout)
            stderr_text, stderr_truncated = read(stderr)

            return RunResult(
                exit_code=status,
                stdout=stdout_text,
                stdout_truncated=stdout_truncated,
                stderr=stderr_text,
                stderr_truncated=stderr_truncated,
            )
