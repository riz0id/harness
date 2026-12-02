from tool_io.spec.tool import Tool
from tool_io.tools.editor import Editor
from tool_io.tools.terminal import Terminal


def tool_of(tool: Tool) -> _:
    return tool.value
