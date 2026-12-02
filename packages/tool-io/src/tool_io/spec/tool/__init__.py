# Generated from TypeSpec. Do not edit.

from enum import Enum

from ..editor import Editor
from ..terminal import Terminal


class Tool(Enum):
    EDITOR = Editor
    """Reads, searches, writes, and replaces text in text files in the workspace."""
    TERMINAL = Terminal
    """Runs programs in the workspace."""
