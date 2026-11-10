from pathlib import Path
from typing import Self, override

import tool_io.spec.editor as Spec
from sandbox import normalize_path
from tool_io.spec.errors import NotText
from tool_io.spec.read import OffsetOutOfRange, ReadInput, ReadResult
from tool_io.spec.update import NoChange, UpdateInput, UpdateResult
from tool_io.spec.write import PathTakenError, WriteInput, WriteResult

__all__: list[str] = ["Editor"]

MAX_BYTES: int = 256 * 1024
MAX_LINE_LENGTH: int = 2000


class Editor(Spec.Editor):
    """
    Read and update files on the local filesystem under the root of :attr:`sandbox`.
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

        stop: int | None = (
            None if arguments.limit is None else arguments.offset + arguments.limit
        )
        index: int = 0
        kept: list[str] = []
        size: int = 0
        truncated: bool = False

        try:
            with arguments.path.open("rb") as file:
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
        except UnicodeDecodeError:
            raise NotText(path=arguments.path)

        if index < arguments.offset:
            raise OffsetOutOfRange(offset=arguments.offset, total_lines=index)

        return ReadResult(
            path=arguments.path,
            content="\n".join(kept),
            start_line=arguments.offset,
            end_line=arguments.offset + len(kept),
            total_lines=len(kept),
            truncated=truncated,
        )

    @override
    def update(self: Self, arguments: UpdateInput) -> UpdateResult:
        """
        Replace exact text in a text file in the workspace of :attr:`sandbox`.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.update.UpdateInput
        :returns: The path updated and the number of occurrences replaced.
        :rtype: ~tool_io.spec.update.UpdateResult
        :raises Denied: If the sandbox does not grant write access to the path, the
            path escapes the sandbox root, or the operating system denies access.
        :raises FileNotFound: If no file exists at the path.
        :raises NotAFile: If the path names a directory or another non-file entry.
        :raises NotText: If the file is not valid UTF-8 text.
        :raises NoChange: If ``old_string`` and ``new_string`` are the same.
        """

        if arguments.old_string == arguments.new_string:
            raise NoChange(text=arguments.new_string)

        try:
            text: str = arguments.path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise NotText(path=arguments.path)

        replacements: int = text.count(arguments.old_string)

        if replacements > 0:
            arguments.path.write_bytes(
                text.replace(arguments.old_string, arguments.new_string).encode("utf-8")
            )

        return UpdateResult(path=arguments.path, replacements=replacements)

    @override
    def write(self: Self, arguments: WriteInput) -> WriteResult:
        """
        Create a text file, or replace all of the text in one, in the workspace of
        :attr:`sandbox`.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.write.WriteInput
        :returns: The path written.
        :rtype: ~tool_io.spec.write.WriteResult
        :raises Denied: If the sandbox does not grant write access to the path, or
            the path escapes the sandbox root.
        :raises PathTakenError: If the path is already taken by an entry that is
            not a regular file.
        """

        path: Path = normalize_path(arguments.path, self.sandbox.root)

        if path.exists() and not path.is_file():
            raise PathTakenError(path=path)

        path.write_bytes(arguments.content.encode("utf-8"))

        return WriteResult(path=path)
