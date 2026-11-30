# Generated from TypeSpec. Do not edit.

from ..run import RunInput, RunInputField, RunResult
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import replace
from enum import StrEnum
from functools import wraps
from sandbox import Sandbox
from sandbox.spec import Access
from typing import Self


class TerminalOp(StrEnum):
    RUN = "run"
    """Run a program to completion and return its exit status and output."""


class Terminal(ABC):
    """Runs programs in the workspace."""

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    @staticmethod
    def access() -> dict[TerminalOp, dict[RunInputField, Access]]:
        return {
            TerminalOp.RUN: RunInput.access(),
        }

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "run" in cls.__dict__ and not getattr(cls.__dict__["run"], "__isabstractmethod__", False):
            setattr(cls, "run", check_run(cls.__dict__["run"]))

    @abstractmethod
    def run(self: Self, arguments: RunInput) -> RunResult:
        """Run a program to completion and return its exit status and output."""


def check_run(run: Callable[[Terminal, RunInput], RunResult]) -> Callable[[Terminal, RunInput], RunResult]:
    @wraps(run)
    def checked(self: Terminal, arguments: RunInput) -> RunResult:
        resolved: RunInput = replace(arguments, program=self.sandbox.check(arguments.program, Access.EXECUTE))
        return run(self, resolved)

    return checked
