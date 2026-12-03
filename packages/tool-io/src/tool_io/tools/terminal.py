import errno
import subprocess
from pathlib import Path
from typing import Self, overload, override

from commands.spec.cat import Cat
from commands.spec.chmod import Chmod
from commands.spec.cp import Cp
from commands.spec.grep import Grep
from commands.spec.ls import Ls
from commands.spec.mv import Mv
from commands.spec.rg import Rg
from commands.spec.stat import Stat
from sandbox import Access

import tool_io.spec.tools.terminal as Spec
from tool_io.spec.tools.terminal.run import NotExecutable, RunInput, RunResult, TimedOut

__all__: list[str] = ["Command", "Terminal"]

type Command = Cat | Chmod | Cp | Grep | Ls | Mv | Rg | Stat


class Terminal(Spec.Terminal):
    """
    Run programs that :attr:`sandbox` grants execute access to.
    """

    @overload
    def run(self: Self, arguments: RunInput) -> RunResult: ...

    @overload
    def run(self: Self, arguments: Command) -> RunResult: ...

    @override
    def run(self: Self, arguments: RunInput | Command) -> RunResult:
        """
        Run a program or a command to completion in the root of :attr:`sandbox`.

        A program is given no standard input, and is killed when the timeout
        of the call elapses. A command is checked against :attr:`sandbox` and
        run by its own ``run`` method, with no standard input and no timeout.
        Output that is not valid UTF-8 text is decoded with replacement
        characters.

        :param arguments: The arguments of the call, or a parsed command.
        :type arguments: ~tool_io.spec.tools.terminal.run.RunInput |
            ~tool_io.tools.terminal.Command
        :returns: The exit status and output of the program.
        :rtype: ~tool_io.spec.tools.terminal.run.RunResult
        :raises PermissionError: If the sandbox does not grant execute access to the
            program or the access a command needs to one of its paths, or the
            operating system denies it.
        :raises FileNotFoundError: If no regular file exists at the program path,
            or the program of a command is not on the search path.
        :raises NotExecutable: If the operating system cannot execute the file.
        :raises TimedOut: If the program does not finish within the timeout.
        """

        if not isinstance(arguments, RunInput):
            ran: subprocess.CompletedProcess[bytes] = arguments.run(self.sandbox)

            return RunResult(
                program=Path(ran.args[0]),
                exit_code=ran.returncode,
                stdout=ran.stdout.decode("utf-8", errors="replace"),
                stderr=ran.stderr.decode("utf-8", errors="replace"),
            )

        self.sandbox.check_file(arguments.program, Access.EXECUTE)

        try:
            completed: subprocess.CompletedProcess[bytes] = subprocess.run(
                [arguments.program, *arguments.args],
                cwd=self.sandbox.root,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
                timeout=arguments.timeout,
            )
        except subprocess.TimeoutExpired as error:
            raise TimedOut(
                path=arguments.program,
                timeout=arguments.timeout,
                stdout=(error.stdout or b"").decode("utf-8", errors="replace"),
                stderr=(error.stderr or b"").decode("utf-8", errors="replace"),
            )
        except OSError as error:
            if error.errno == errno.ENOEXEC:
                raise NotExecutable(path=arguments.program)
            raise

        return RunResult(
            program=arguments.program,
            exit_code=completed.returncode,
            stdout=completed.stdout.decode("utf-8", errors="replace"),
            stderr=completed.stderr.decode("utf-8", errors="replace"),
        )
