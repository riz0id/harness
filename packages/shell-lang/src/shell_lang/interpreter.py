import errno
import os
import shutil
import subprocess
import time
from contextlib import AbstractContextManager, ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Self
from uuid import UUID, uuid4

import click
from sandbox import Access, Sandbox

from shell_lang.ast import (
    AndOr,
    AndOrOp,
    Assignment,
    Duplicate,
    For,
    If,
    Pipeline,
    Program,
    RedirectOp,
    SimpleCommand,
    Stage,
    While,
)
from shell_lang.builtins import bracket, test
from shell_lang.errors import DeadlineExceeded, InvalidArguments, UnknownCommand
from shell_lang.events import CommandFinished, CommandRefused, CommandStarted, Event
from shell_lang.expansion import expand
from shell_lang.runtime import Command, Runtime

__all__: list[str] = ["run"]

TRUE: str = "true"
FALSE: str = "false"
TEST: str = "test"
BRACKET: str = "["
BREAK: str = "break"
CONTINUE: str = "continue"
BUILTINS: frozenset[str] = frozenset({TRUE, FALSE, TEST, BRACKET, BREAK, CONTINUE})
STANDARD_INPUT: int = 0
STANDARD_OUTPUT: int = 1
STANDARD_ERROR: int = 2


class Break(Exception):
    pass


class Continue(Exception):
    pass


def open_target(
    sandbox: Sandbox, op: RedirectOp, target: Path
) -> AbstractContextManager[int]:
    match op:
        case RedirectOp.INPUT:
            return sandbox.open(target, Access.READ)
        case RedirectOp.OUTPUT:
            return sandbox.create(target)
        case RedirectOp.APPEND:
            return sandbox.append(target)


@dataclass
class Prepared:
    uuid: UUID
    name: str | None
    arguments: list[str]
    command: Command | None
    executable: Path | None
    environment: dict[str, str]
    bare: list[Assignment]
    redirections: list[tuple[int, int] | Duplicate]


@dataclass
class Interpreter:
    runtime: Runtime
    stdout: int
    stderr: int
    deadline: float
    loops: int = 0

    def check_deadline(self: Self) -> None:
        if time.monotonic() >= self.deadline:
            raise DeadlineExceeded()

    def emit(self: Self, event: Event) -> None:
        for listener in self.runtime.listeners:
            listener(event)

    def run_items(self: Self, items: list[AndOr]) -> int:
        status: int = 0

        for item in items:
            status: int = self.run_and_or(item)

        return status

    def run_and_or(self: Self, item: AndOr) -> int:
        status: int = self.run_pipeline(item.first)

        for op, pipeline in item.rest:
            if (status == 0) == (op == AndOrOp.AND):
                status: int = self.run_pipeline(pipeline)

        return status

    def run_pipeline(self: Self, pipeline: Pipeline) -> int:
        stage: Stage = pipeline.commands[0]
        status: int = (
            self.run_simple(pipeline.commands)
            if isinstance(stage, SimpleCommand)
            else self.run_compound(stage)
        )
        self.runtime.status = status

        return status

    def run_compound(self: Self, stage: Stage) -> int:
        match stage:
            case If():
                return self.run_if(stage)
            case While():
                return self.run_while(stage)
            case For():
                return self.run_for(stage)
            case SimpleCommand():
                return self.run_simple([stage])

    def run_if(self: Self, node: If) -> int:
        if self.run_items(node.condition) == 0:
            return self.run_items(node.then)
        else:
            return self.run_items(node.otherwise)

    def run_while(self: Self, loop: While) -> int:
        status: int = 0
        self.loops = self.loops + 1

        try:
            while True:
                self.check_deadline()

                try:
                    if (self.run_items(loop.condition) == 0) == loop.until:
                        break

                    status: int = self.run_items(loop.body)
                except Break:
                    break
                except Continue:
                    continue
        finally:
            self.loops = self.loops - 1

        return status

    def run_for(self: Self, loop: For) -> int:
        status: int = 0
        values: list[str] = [
            value
            for word in loop.items
            for value in expand(self.runtime, word, True, self.deadline)
        ]
        self.loops = self.loops + 1

        try:
            for value in values:
                self.check_deadline()
                self.runtime.variables[loop.name] = value

                try:
                    status: int = self.run_items(loop.body)
                except Break:
                    break
                except Continue:
                    continue
        finally:
            self.loops = self.loops - 1

        return status

    def prepare(self: Self, stage: Stage, redirects: ExitStack) -> Prepared:
        if not isinstance(stage, SimpleCommand):
            raise InvalidArguments(
                command="|", message="a compound command cannot be piped"
            )

        invocation: UUID = uuid4()
        words: list[str] = [
            value
            for word in stage.words
            for value in expand(self.runtime, word, True, self.deadline)
        ]
        name: str | None = words[0] if len(words) > 0 else None
        environment: dict[str, str] = (
            {
                assignment.name: expand(
                    self.runtime, assignment.value, False, self.deadline
                )[0]
                for assignment in stage.assignments
            }
            if name is not None
            else {}
        )
        bare: list[Assignment] = stage.assignments if name is None else []
        command: Command | None = None
        executable: Path | None = None

        if name is not None and name not in BUILTINS:
            if name not in self.runtime.commands:
                raise UnknownCommand(name=name)

            try:
                command: Command | None = self.runtime.commands[name].parse(words[1:])
            except click.ClickException as error:
                refusal: InvalidArguments = InvalidArguments(
                    command=name, message=error.format_message()
                )
                self.emit(CommandRefused(uuid=invocation, name=name, error=refusal))
                raise refusal

            try:
                command.check(self.runtime.sandbox)
            except PermissionError as error:
                self.emit(CommandRefused(uuid=invocation, name=name, error=error))
                raise
            found: str | None = shutil.which(name)

            if found is None:
                raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), name)

            executable: Path | None = Path(found)

        redirections: list[tuple[int, int] | Duplicate] = []

        for redirect in stage.redirects:
            if isinstance(redirect, Duplicate):
                redirections.append(redirect)
                continue

            target: Path = Path(
                expand(self.runtime, redirect.target, False, self.deadline)[0]
            )
            descriptor: int = redirects.enter_context(
                open_target(self.runtime.sandbox, redirect.op, target)
            )
            redirections.append(
                (
                    (
                        STANDARD_INPUT
                        if redirect.op == RedirectOp.INPUT
                        else STANDARD_OUTPUT
                    )
                    if redirect.descriptor is None
                    else redirect.descriptor,
                    descriptor,
                )
            )

        return Prepared(
            uuid=invocation,
            name=name,
            arguments=words[1:],
            command=command,
            executable=executable,
            environment=environment,
            bare=bare,
            redirections=redirections,
        )

    def builtin(self: Self, name: str, arguments: list[str], alone: bool) -> int:
        match name:
            case "true":
                return 0
            case "false":
                return 1
            case "test":
                return 0 if test(self.runtime.sandbox, arguments) else 1
            case "[":
                return 0 if bracket(self.runtime.sandbox, arguments) else 1
            case _ if self.loops == 0 or not alone:
                raise InvalidArguments(
                    command=name, message="only meaningful alone in a loop"
                )
            case _ if len(arguments) > 0:
                raise InvalidArguments(command=name, message="takes no arguments")
            case "break":
                raise Break()
            case _:
                raise Continue()

    def run_simple(self: Self, stages: list[Stage]) -> int:
        opened: list[int] = []
        processes: list[subprocess.Popen[bytes]] = []
        invocations: list[tuple[UUID, str]] = []
        redirects: ExitStack = ExitStack()

        try:
            prepared: list[Prepared] = [
                self.prepare(stage, redirects) for stage in stages
            ]
            opened.append(os.open(os.devnull, os.O_RDONLY))
            reading: int = opened[-1]
            status: int = 0
            last: subprocess.Popen[bytes] | None = None

            for index, item in enumerate(prepared):
                if index == len(prepared) - 1:
                    writing: int = self.stdout
                    following: int = reading
                else:
                    pipe: tuple[int, int] = os.pipe()
                    opened.extend(pipe)
                    writing: int = pipe[1]
                    following: int = pipe[0]

                table: dict[int, int] = {
                    STANDARD_INPUT: reading,
                    STANDARD_OUTPUT: writing,
                    STANDARD_ERROR: self.stderr,
                }

                for redirection in item.redirections:
                    if isinstance(redirection, Duplicate):
                        table[redirection.descriptor] = table[redirection.target]
                    else:
                        table[redirection[0]] = redirection[1]

                last: subprocess.Popen[bytes] | None = None

                if item.name is None:
                    for assignment in item.bare:
                        value: str = expand(
                            self.runtime, assignment.value, False, self.deadline
                        )[0]
                        self.runtime.variables[assignment.name] = value
                    status: int = 0
                elif item.command is None or item.executable is None:
                    status: int = self.builtin(
                        item.name, item.arguments, len(prepared) == 1
                    )
                else:
                    self.emit(
                        CommandStarted(
                            uuid=item.uuid, name=item.name, arguments=item.arguments
                        )
                    )
                    invocations.append((item.uuid, item.name))
                    processes.append(
                        item.command.start(
                            self.runtime.sandbox,
                            item.executable,
                            item.environment,
                            table[STANDARD_INPUT],
                            table[STANDARD_OUTPUT],
                            table[STANDARD_ERROR],
                        )
                    )
                    last: subprocess.Popen[bytes] | None = processes[-1]

                reading: int = following

            for descriptor in opened:
                os.close(descriptor)

            opened.clear()
            redirects.close()

            for (uuid, name), process in zip(invocations, processes, strict=True):
                try:
                    process.wait(timeout=max(self.deadline - time.monotonic(), 0))
                except subprocess.TimeoutExpired:
                    raise DeadlineExceeded()

                self.emit(
                    CommandFinished(
                        uuid=uuid, name=name, status=int(process.returncode)
                    )
                )

            return status if last is None else int(last.returncode)
        finally:
            redirects.close()

            for descriptor in opened:
                os.close(descriptor)

            for process in processes:
                if process.poll() is None:
                    process.kill()
                    process.wait()


def run(
    runtime: Runtime, program: Program, stdout: int, stderr: int, deadline: float
) -> int:
    """
    Run *program* with *runtime* until it ends or *deadline* passes.

    Items run in order, and a pipeline runs every command in it at once,
    joined by pipes. Every command of a pipeline is expanded, parsed and
    checked against the sandbox of *runtime*, and every file it redirects is
    opened, before any command of the pipeline starts. ``test``, ``[``,
    ``true``, ``false``, ``break`` and ``continue`` are built in, and every
    other name must be a command of *runtime*. Programs read no standard
    input unless it is redirected.

    :param runtime: The runtime to run with. Its variables and status are
        updated as the program runs.
    :type runtime: ~shell_lang.runtime.Runtime
    :param program: The program to run.
    :type program: ~shell_lang.ast.Program
    :param stdout: The descriptor that standard output is written to.
    :type stdout: int
    :param stderr: The descriptor that standard error is written to.
    :type stderr: int
    :param deadline: The :func:`time.monotonic` time by which the program must
        end.
    :type deadline: float
    :returns: The exit status of the last pipeline run, or 0 if none ran.
    :rtype: int
    :raises UnknownCommand: If a command names neither a built-in nor a
        command of *runtime*.
    :raises InvalidArguments: If a command is given arguments it does not
        accept.
    :raises UnsetVariable: If a word refers to a variable that is not set.
    :raises PermissionError: If the sandbox does not grant the access a
        command or a redirection needs to one of its paths.
    :raises FileNotFoundError: If the program of a command is not on the search
        path of the host, or a redirection names a path that is not a regular file.
    :raises DeadlineExceeded: If *deadline* passes before the program ends.
    """

    return Interpreter(
        runtime=runtime, stdout=stdout, stderr=stderr, deadline=deadline
    ).run_items(program.items)
