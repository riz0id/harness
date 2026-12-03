# Generated from TypeSpec. Do not edit.

from abc import abstractmethod
from collections.abc import Callable
from dataclasses import replace
from enum import StrEnum
from functools import wraps
from typing import Any, ClassVar, Self, override

from sandbox import Sandbox
from sandbox.spec import Access

from ...errors import InvalidInput
from ...runtime.tool import Tool
from .run import RunError, RunInput, RunInputField, RunResult


class TerminalOp(StrEnum):
    RUN = "run"
    """Run a program to completion and return its exit status and output."""


class Terminal(Tool[TerminalOp, RunResult]):
    """Runs programs in the workspace."""

    ERRORS: ClassVar[tuple[type[Exception], ...]] = (
        FileNotFoundError,
        PermissionError,
        RunError,
        InvalidInput,
    )

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    @staticmethod
    def access() -> dict[TerminalOp, dict[RunInputField, Access]]:
        return {
            TerminalOp.RUN: RunInput.access(),
        }

    @staticmethod
    @override
    def ops() -> type[TerminalOp]:
        return TerminalOp

    @staticmethod
    @override
    def message_schema() -> list[dict[str, Any]]:
        return [
            {
                "name": "run",
                "description": "Run a program to completion and return its exit status and output.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "program": {
                            "type": "string",
                            "description": "Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path.",
                        },
                        "args": {
                            "type": "array",
                            "description": "The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion.",
                            "items": {
                                "type": "string",
                            },
                        },
                        "timeout": {
                            "type": "integer",
                            "description": "Most seconds the program may run for before it is killed. 120 when omitted.",
                            "default": 120,
                        },
                    },
                    "required": [
                        "program",
                        "args",
                    ],
                    "additionalProperties": False,
                },
            },
        ]

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__ and not getattr(
            cls.__dict__["run"], "__isabstractmethod__", False
        ):
            setattr(cls, "run", check_run(cls.__dict__["run"]))

    @abstractmethod
    def run(self: Self, arguments: RunInput) -> RunResult:
        """Run a program to completion and return its exit status and output."""

    @override
    def dispatch(self: Self, op: TerminalOp, data: dict[str, object]) -> RunResult:
        match op:
            case TerminalOp.RUN:
                return self.run(RunInput.parse(data))

    @override
    def call(self: Self, name: str, data: dict[str, object]) -> dict[str, object]:
        return self.dispatch(TerminalOp(name), data).unstructure()


def check_run(
    run: Callable[[Terminal, RunInput], RunResult],
) -> Callable[[Terminal, RunInput], RunResult]:
    @wraps(run)
    def checked(self: Terminal, arguments: RunInput) -> RunResult:
        if not isinstance(arguments, RunInput):
            return run(self, arguments)
        resolved: RunInput = replace(
            arguments, program=self.sandbox.check(arguments.program, Access.EXECUTE)
        )
        return run(self, resolved)

    return checked
