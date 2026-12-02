import errno
import subprocess
from typing import Self, override

from sandbox import Access

import tool_io.spec.tools.terminal as Spec
from tool_io.spec.tools.terminal.run import NotExecutable, RunInput, RunResult, TimedOut

__all__: list[str] = ["Terminal"]


class Terminal(Spec.Terminal):
    """
    Run programs that :attr:`sandbox` grants execute access to.
    """

    @override
    def run(self: Self, arguments: RunInput) -> RunResult:
        """
        Run a program to completion in the root of :attr:`sandbox`.

        The program is given no standard input, and is killed when the timeout
        of the call elapses. Output that is not valid UTF-8 text is decoded with
        replacement characters.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.terminal.run.RunInput
        :returns: The exit status and output of the program.
        :rtype: ~tool_io.spec.tools.terminal.run.RunResult
        :raises PermissionError: If the sandbox does not grant execute access to the
            program, or the operating system denies it.
        :raises FileNotFoundError: If no regular file exists at the program path.
        :raises NotExecutable: If the operating system cannot execute the file.
        :raises TimedOut: If the program does not finish within the timeout.
        """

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
