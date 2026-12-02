from dataclasses import dataclass
from typing import Self, override

from tool_io.spec.tools.editor import Editor, EditorOp
from tool_io.spec.tools.terminal import Terminal, TerminalOp

__all__: list[str] = ["ToolOutcome", "UnknownTool", "call_tool"]


@dataclass(kw_only=True)
class UnknownTool(Exception):
    name: str

    @override
    def __str__(self: Self) -> str:
        return f"{self.name} is not a tool"


@dataclass(kw_only=True)
class ToolOutcome:
    content: dict[str, object] | str
    is_error: bool


def call_tool(
    editor: Editor, terminal: Terminal, name: str, data: dict[str, object]
) -> ToolOutcome:
    try:
        if name in EditorOp:
            return ToolOutcome(
                content=editor.dispatch(EditorOp(name), data).unstructure(),
                is_error=False,
            )
        if name in TerminalOp:
            return ToolOutcome(
                content=terminal.dispatch(TerminalOp(name), data).unstructure(),
                is_error=False,
            )
        raise UnknownTool(name=name)
    except (*Editor.ERRORS, *Terminal.ERRORS, UnknownTool) as error:
        return ToolOutcome(content=str(error), is_error=True)
