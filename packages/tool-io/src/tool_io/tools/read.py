import posixpath
from pathlib import Path
from typing import Self, override

from sandbox.spec import Denied
from tool_io.spec.read import (
    FileNotFound,
    NotAFile,
    NotText,
    OffsetOutOfRange,
    Read,
    ReadInput,
    ReadResult,
)

__all__: list[str] = ["LocalRead"]

MAX_BYTES: int = 256 * 1024
MAX_LINE_LENGTH: int = 2000


class LocalRead(Read):
    """
    Read files from the local filesystem under the root of :attr:`sandbox`.
    """

    @override
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """
        Read a range of lines from a text file in the workspace of :attr:`sandbox`.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.read.ReadInput
        :returns: The lines read, with their range and whether they were cut short.
        :rtype: ~tool_io.spec.read.ReadResult
        :raises Denied: If the operating system denies the read.
        :raises FileNotFound: If no file exists at the path.
        :raises NotAFile: If the path names a directory or another non-file entry.
        :raises NotText: If the file is not valid UTF-8 text.
        :raises OffsetOutOfRange: If the offset is greater than the number of lines
            in the file.
        """

        path: Path = Path(posixpath.normpath(self.sandbox.root / arguments.path))

        if not path.exists():
            raise FileNotFound(path=path)

        if not path.is_file():
            raise NotAFile(path=path)

        try:
            text: str = path.read_bytes().decode("utf-8")
        except PermissionError:
            raise Denied(path=path)
        except UnicodeDecodeError:
            raise NotText(path=path)

        lines: list[str] = text.splitlines()
        total_lines: int = len(lines)

        if arguments.offset > total_lines:
            raise OffsetOutOfRange(offset=arguments.offset, total_lines=total_lines)

        stop: int = (
            total_lines
            if arguments.limit is None
            else min(total_lines, arguments.offset + arguments.limit)
        )
        kept: list[str] = []
        size: int = 0
        truncated: bool = False

        for line in lines[arguments.offset : stop]:
            cut: str = line[:MAX_LINE_LENGTH]
            cost: int = len(cut.encode("utf-8")) + 1

            if size + cost > MAX_BYTES:
                truncated: bool = True
                break

            kept.append(cut)
            size: int = size + cost
            truncated: bool = truncated or cut != line

        return ReadResult(
            path=path,
            content="\n".join(kept),
            start_line=arguments.offset,
            end_line=arguments.offset + len(kept),
            total_lines=total_lines,
            truncated=truncated,
        )
