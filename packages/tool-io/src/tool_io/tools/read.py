import os
import posixpath
import stat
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
        :raises Denied: If the sandbox does not grant read access to the path, the
            path escapes the sandbox root, or the operating system denies access.
        :raises FileNotFound: If no file exists at the path.
        :raises NotAFile: If the path names a directory or another non-file entry.
        :raises NotText: If a line read from the file is not valid UTF-8 text.
        :raises OffsetOutOfRange: If the offset is greater than the number of lines
            in the file.
        """

        path: Path = Path(posixpath.normpath(self.sandbox.root / arguments.path))

        try:
            status: os.stat_result = path.stat()
        except PermissionError:
            raise Denied(path=path)
        except (FileNotFoundError, NotADirectoryError):
            raise FileNotFound(path=path)

        if not stat.S_ISREG(status.st_mode):
            raise NotAFile(path=path)

        stop: int | None = (
            None if arguments.limit is None else arguments.offset + arguments.limit
        )
        index: int = 0
        kept: list[str] = []
        size: int = 0
        truncated: bool = False

        try:
            with path.open("rb") as file:
                for raw in file:
                    if stop is not None and index >= stop:
                        break

                    if index >= arguments.offset:
                        line: str = (
                            raw.removesuffix(b"\n").removesuffix(b"\r").decode("utf-8")
                        )
                        cut: str = line[:MAX_LINE_LENGTH]
                        cost: int = len(cut.encode("utf-8")) + 1

                        if size + cost > MAX_BYTES:
                            truncated: bool = True
                            break

                        kept.append(cut)
                        size: int = size + cost
                        truncated: bool = truncated or cut != line

                    index: int = index + 1
        except PermissionError:
            raise Denied(path=path)
        except UnicodeDecodeError:
            raise NotText(path=path)

        if index < arguments.offset:
            raise OffsetOutOfRange(offset=arguments.offset, total_lines=index)

        return ReadResult(
            path=path,
            content="\n".join(kept),
            start_line=arguments.offset,
            end_line=arguments.offset + len(kept),
            total_lines=len(kept),
            truncated=truncated,
        )
