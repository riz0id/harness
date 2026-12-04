import json
from dataclasses import dataclass, field
from typing import Any, Self, override

from anthropic.types import (
    Message,
    ToolParam,
    ToolResultBlockParam,
    ToolUseBlock,
)
from sandbox import Sandbox
from tool_io.spec.runtime.tool import Tool
from tool_io.tools.editor import Editor
from tool_io.tools.terminal import Terminal

__all__: list[str] = ["Harness", "default_tools"]


def default_tools(sandbox: Sandbox) -> list[Tool[Any, Any]]:
    return [Editor(sandbox), Terminal(sandbox)]


@dataclass(kw_only=True)
class UnknownTool(Exception):
    name: str

    @override
    def __str__(self: Self) -> str:
        return f"{self.name} is not a tool"


@dataclass(kw_only=True)
class DuplicateOp(Exception):
    name: str

    @override
    def __str__(self: Self) -> str:
        return f"{self.name} is an op of more than one tool"


@dataclass(kw_only=True)
class Harness:
    tools: list[Tool[Any, Any]]
    ops: dict[str, Tool[Any, Any]] = field(init=False, repr=False)
    errors: tuple[type[Exception], ...] = field(init=False, repr=False)

    def __post_init__(self: Self) -> None:
        self.ops: dict[str, Tool[Any, Any]] = {}

        for tool in self.tools:
            for op in tool.ops():
                name: str = str(op)

                if name in self.ops:
                    raise DuplicateOp(name=name)

                self.ops[name] = tool

        self.errors: tuple[type[Exception], ...] = tuple(
            error for tool in self.tools for error in tool.ERRORS
        )

    def definitions(self: Self) -> list[ToolParam]:
        return [
            ToolParam(
                name=schema["name"],
                description=schema["description"],
                input_schema=schema["input_schema"],
            )
            for tool in self.tools
            for schema in tool.message_schema()
        ]

    def handle_tool_use(self: Self, call: ToolUseBlock) -> ToolResultBlockParam:
        try:
            match self.ops.get(call.name):
                case None:
                    raise UnknownTool(name=call.name)
                case tool:
                    result: dict[str, object] = tool.call(
                        name=call.name, data=call.input
                    )
        except (*self.errors, UnknownTool) as error:
            return ToolResultBlockParam(
                type="tool_result",
                tool_use_id=call.id,
                content=str(error),
                is_error=True,
            )

        return ToolResultBlockParam(
            type="tool_result",
            tool_use_id=call.id,
            content=json.dumps(result, ensure_ascii=False),
        )

    def handle_message(self: Self, message: Message) -> list[ToolResultBlockParam]:
        return [
            self.handle_tool_use(call=block)
            for block in message.content
            if isinstance(block, ToolUseBlock)
        ]
