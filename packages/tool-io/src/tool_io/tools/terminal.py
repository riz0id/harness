import errno
import shlex
import subprocess
from typing import Self, override

from shell_lang import expand
from shell_lang.forms import Script

import tool_io.spec.terminal as Spec
from tool_io.spec.run import NotExecutable, RunInput, RunResult

__all__: list[str] = ["Terminal"]


class Terminal(Spec.Terminal):
    """
    Run programs that :attr:`sandbox` grants execute access to.
    """

    @override
    def run(self: Self, arguments: RunInput) -> RunResult:
        """
        Run a program to completion in the root of :attr:`sandbox`.

        The program is given no standard input. Output that is not valid UTF-8
        text is decoded with replacement characters.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.run.RunInput
        :returns: The exit status and output of the program.
        :rtype: ~tool_io.spec.run.RunResult
        :raises PermissionError: If the sandbox does not grant execute access to the
            program, or the operating system denies it.
        :raises FileNotFoundError: If no regular file exists at the program path.
        :raises NotExecutable: If the operating system cannot execute the file.
        """

        text: str = shlex.join([str(arguments.program), *arguments.args])
        parsed: Script = expand(text)

        try:
            completed: subprocess.CompletedProcess[bytes] = subprocess.run(
                [arguments.program, *arguments.args],
                cwd=self.sandbox.root,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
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
