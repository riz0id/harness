from dataclasses import dataclass


@dataclass(kw_only=True)
class ReadInput:
    """Arguments for one call of the read tool."""
    path: str
    """Path of the file to read. A relative path is resolved against the workspace root."""
    offset: int = 1
    """Line number to start reading from, counting from 1."""
    limit: int = 2000
    """Most lines to return, starting at `offset`."""


@dataclass(kw_only=True)
class ReadResult:
    """A range of lines read from a text file."""
    path: str
    """The path that was read, resolved to an absolute path."""
    content: str
    """The lines read, joined with newlines. Lines longer than the line limit are cut short."""
    start_line: int
    """Line number of the first line in `content`."""
    end_line: int
    """Line number of the last line in `content`."""
    total_lines: int
    """Number of lines in the whole file."""
    truncated: bool
    """Whether `content` stopped short of the requested range because it reached the size limit, or because a line was cut."""


@dataclass(kw_only=True)
class FileNotFound:
    """No file exists at the path."""
    path: str


@dataclass(kw_only=True)
class NotAFile:
    """The path names a directory or another non-file entry."""
    path: str


@dataclass(kw_only=True)
class NotText:
    """The file is not valid UTF-8 text."""
    path: str


@dataclass(kw_only=True)
class ReadDenied:
    """The sandbox does not grant read access to the path, or the path escapes the workspace root."""
    path: str


@dataclass(kw_only=True)
class OffsetOutOfRange:
    """`offset` is past the end of the file."""
    offset: int
    total_lines: int
