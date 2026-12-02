from tool_io.tools.editor import Editor
from tool_io.tools.terminal import Terminal

tools: list[type[Editor | Terminal]] = [
    Editor,
    Terminal,
]
