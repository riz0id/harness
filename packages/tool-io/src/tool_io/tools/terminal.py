import os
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

__all__: list[str] = ["Terminal"]


def read(file: IO[bytes]) -> str:
    file.seek(0)
    return file.read().decode("utf-8", errors="replace")


class Terminal(Spec.Terminal):
    """
    Run shell source in the root of :attr:`sandbox`, with one
    :class:`~shell_lang.runtime.Runtime` kept across calls.

    :ivar sandbox: The sandbox every path the source names is checked against.
    :vartype sandbox: ~sandbox.Sandbox
    :ivar runtime: The runtime every call runs with, which starts with a copy
        of the environment of this process as its variables.
    :vartype runtime: ~shell_lang.runtime.Runtime
    """

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox
        self.runtime: Runtime = Runtime(
            sandbox=sandbox, commands=COMMANDS, variables=dict(os.environ)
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
            search path.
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
                raise TimedOut(
                    timeout=arguments.timeout, stdout=read(stdout), stderr=read(stderr)
                )

            return RunResult(exit_code=status, stdout=read(stdout), stderr=read(stderr))
