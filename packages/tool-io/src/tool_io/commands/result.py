# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass


@dataclass(kw_only=True)
class CommandResult:
    exit_code: int
    stdout: str
    stderr: str
