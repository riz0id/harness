# Generated from TypeSpec. Do not edit.

from abc import abstractmethod
from enum import StrEnum
from typing import Any, ClassVar, Self, override

from sandbox.spec import Access

from ...errors import InvalidInput
from ...runtime.tool import Tool
from .run import RunError, RunInput, RunInputField, RunResult


class TerminalOp(StrEnum):
    RUN = "run"
    """Run shell source to completion and return the status of its last pipeline and its output."""


class Terminal(Tool[TerminalOp, RunResult]):
    """Runs shell source in the workspace."""

    ERRORS: ClassVar[tuple[type[Exception], ...]] = (
        FileNotFoundError,
        PermissionError,
        RunError,
        InvalidInput,
    )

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
                "description": "Run shell source to completion and return the status of its last pipeline and its output.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "source": {
                            "type": "string",
                            "description": "The shell source to run.",
                        },
                        "timeout": {
                            "type": "integer",
                            "description": "Most seconds the whole source may run for before it is stopped. 120 when omitted.",
                            "default": 120,
                        },
                    },
                    "required": [
                        "source",
                    ],
                    "additionalProperties": False,
                },
            },
        ]

    @abstractmethod
    def run(self: Self, arguments: RunInput) -> RunResult:
        """Run shell source to completion and return the status of its last pipeline and its output."""

    @override
    def dispatch(self: Self, op: TerminalOp, data: dict[str, object]) -> RunResult:
        match op:
            case TerminalOp.RUN:
                return self.run(RunInput.parse(data))

    @override
    def call(self: Self, name: str, data: dict[str, object]) -> dict[str, object]:
        return self.dispatch(TerminalOp(name), data).unstructure()
