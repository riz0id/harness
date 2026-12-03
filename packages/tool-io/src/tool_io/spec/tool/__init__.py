# Generated from TypeSpec. Do not edit.

from enum import Enum

from ..tools.editor import Editor
from ..tools.terminal import Terminal


class Tools(Enum):
    EDITOR = Editor
    """Reads, searches, writes, and replaces text in text files in the workspace."""
    TERMINAL = Terminal
    """Runs shell source in the workspace."""
