import json
from dataclasses import dataclass
from typing import Self, override

from anthropic.types import Message, ToolParam, ToolResultBlockParam, ToolUseBlock
from tool_io.spec.tool import Tool
from tool_io.spec.tools.editor import Editor, EditorOp
from tool_io.spec.tools.terminal import Terminal, TerminalOp

__all__: list[str] = ["TOOLS", "Harness", "Op"]

type Op = EditorOp | TerminalOp

OPS: dict[str, Op] = {op.value: op for tool in Tool for op in tool.value.ops()}
ERRORS: tuple[type[Exception], ...] = tuple(
    error for tool in Tool for error in tool.value.ERRORS
)
TOOLS: list[ToolParam] = [
    ToolParam(
        name=schema["name"],
        description=schema["description"],
        input_schema=schema["input_schema"],
    )
    for tool in Tool
    for schema in tool.value.message_schema()
]


@dataclass(kw_only=True)
class UnknownTool(Exception):
    name: str

    @override
    def __str__(self: Self) -> str:
        return f"{self.name} is not a tool"


class Harness:
    def __init__(self: Self, editor: Editor, terminal: Terminal) -> None:
        self.editor: Editor = editor
        self.terminal: Terminal = terminal

    def dispatch_tool(self: Self, op: Op, data: dict[str, object]) -> dict[str, object]:
        match op:
            case EditorOp():
                return self.editor.dispatch(op=op, data=data).unstructure()
            case TerminalOp():
                return self.terminal.dispatch(op=op, data=data).unstructure()

    def handle_tool_use(self: Self, call: ToolUseBlock) -> ToolResultBlockParam:
        try:
            match OPS.get(call.name):
                case None:
                    raise UnknownTool(name=call.name)
                case op:
                    result: dict[str, object] = self.dispatch_tool(
                        op=op, data=call.input
                    )
        except (*ERRORS, UnknownTool) as error:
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
