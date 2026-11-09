from dataclasses import dataclass
from typing import Self, override

from anthropic.types import Message

__all__: list[str] = [
    "ConfigError",
    "ModelIOError",
    "RetriesExhausted",
    "StreamInterrupted",
]


class ModelIOError(Exception):
    pass


@dataclass
class ConfigError(ModelIOError):
    setting: str
    expected: str
    found: str

    @override
    def __str__(self: Self) -> str:
        return f"setting {self.setting} must be {self.expected}, found {self.found}"


@dataclass
class StreamInterrupted(ModelIOError):
    partial: Message

    @override
    def __str__(self: Self) -> str:
        return f"stream for message {self.partial.id} failed after content started"


@dataclass
class RetriesExhausted(ModelIOError):
    attempts: int

    @override
    def __str__(self: Self) -> str:
        return f"gave up after {self.attempts} retries"
