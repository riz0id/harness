import math
import re
from pathlib import Path
from typing import Self, override

from sandbox import Access, Expansion

import tool_io.spec.tools.editor as Spec
from tool_io.spec.errors import NotText, OutOfRangeError
from tool_io.spec.tools.editor.read import ReadInput, ReadResult
from tool_io.spec.tools.editor.search import (
    InvalidPatternError,
    SearchInput,
    SearchMatch,
    SearchResult,
)
from tool_io.spec.tools.editor.update import (
    EmptyOldString,
    NoChange,
    UpdateInput,
    UpdateResult,
)
from tool_io.spec.tools.editor.write import (
    NotADirectory,
    PathTakenError,
    WriteInput,
    WriteResult,
)
from tool_io.spec.tools.source_location import SourceLocation, SourceSpan
from tool_io.tools import MAX_CHARACTERS, MAX_MATCHES

__all__: list[str] = ["Editor"]


def advance(location: SourceLocation, text: str) -> SourceLocation:
    """
    Return the location reached by reading *text* starting at *location*.

    Each line feed in *text* starts a new line and resets the column to the
    number of characters after the last one. Every character counts toward the
    offset.

    :param location: The location that *text* starts at.
    :type location: ~tool_io.spec.tools.source_location.SourceLocation
    :param text: The characters read from *location*.
    :type text: str
    :returns: The location one past the last character of *text*.
    :rtype: ~tool_io.spec.tools.source_location.SourceLocation
    """

    newlines: int = text.count("\n")
    tail: str = text.rpartition("\n")[2]

    return SourceLocation(
        line=location.line + newlines,
        column=len(tail) if newlines else location.column + len(tail),
        offset=location.offset + len(text),
    )


class Editor(Spec.Editor):
    """
    Read and update files on the local filesystem under the root of :attr:`sandbox`.
    """

    @override
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """
        Read a range of text from a text file in the workspace of :attr:`sandbox`.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.editor.read.ReadInput
        :returns: The text read, with its range and whether it was cut short.
        :rtype: ~tool_io.spec.tools.editor.read.ReadResult
        :raises OSError: If the sandbox does not grant read access to the path, the
            file has more than one hard link, the operating system denies access, or
            no regular file exists at the path.
        :raises NotText: If the text read from the file is not valid UTF-8 text.
        :raises OutOfRangeError: If the offset is greater than the size of the file.
        """

        budget: int = (
            MAX_CHARACTERS
            if arguments.limit == 0
            else min(arguments.limit, MAX_CHARACTERS)
        )
        capped: bool = budget != arguments.limit
        remaining: int = arguments.offset
        position: SourceLocation = SourceLocation(line=1, column=0, offset=0)

        try:
            with self.sandbox.open_text(
                filepath=arguments.path,
                encoding="utf-8",
                newline="",
            ) as file:
                while remaining > 0:
                    skipped: str = file.read(min(remaining, MAX_CHARACTERS))

                    if skipped == "":
                        raise OutOfRangeError(
                            offset=arguments.offset,
                            file_size=arguments.offset - remaining,
                        )

                    remaining: int = remaining - len(skipped)
                    position: SourceLocation = advance(position, skipped)

                content: str = file.read(budget)
                truncated: bool = capped and file.read(1) != ""
        except UnicodeDecodeError:
            raise NotText(path=arguments.path)

        end: SourceLocation = advance(position, content)

        return ReadResult(
            path=arguments.path,
            content=content,
            span=SourceSpan(start=position, end=end),
            truncated=truncated,
        )

    @override
    def update(self: Self, arguments: UpdateInput) -> UpdateResult:
        """
        Replace exact text in a text file in the workspace of :attr:`sandbox`.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.editor.update.UpdateInput
        :returns: The path updated and the number of occurrences replaced.
        :rtype: ~tool_io.spec.tools.editor.update.UpdateResult
        :raises OSError: If the sandbox does not grant write access to the path, the
            file has more than one hard link, the operating system denies access, or
            no regular file exists at the path.
        :raises NotText: If the file is not valid UTF-8 text.
        :raises NoChange: If ``old_string`` and ``new_string`` are the same.
        :raises EmptyOldString: If ``old_string`` is empty.
        :raises OutOfRangeError: If ``span`` ends past the end of the file.
        """

        if arguments.old_string == "":
            raise EmptyOldString()

        if arguments.old_string == arguments.new_string:
            raise NoChange(text=arguments.new_string)

        with self.sandbox.open_read_write(filepath=arguments.path) as file:
            try:
                text: str = file.read().decode("utf-8")
            except UnicodeDecodeError:
                raise NotText(path=arguments.path)

            span: SourceSpan | None = arguments.span
            start: int = 0 if span is None else span.start.offset
            end: int = len(text) if span is None else span.end.offset

            if end > len(text):
                raise OutOfRangeError(offset=end, file_size=len(text))

            region: str = text[start:end]
            replacements: int = region.count(arguments.old_string)

            if replacements > 0:
                updated: str = (
                    text[:start]
                    + region.replace(arguments.old_string, arguments.new_string)
                    + text[end:]
                )
                file.seek(0)
                file.truncate()
                file.write(updated.encode("utf-8"))

        return UpdateResult(path=arguments.path, replacements=replacements)

    @override
    def write(self: Self, arguments: WriteInput) -> WriteResult:
        """
        Create a text file, or replace all of the text in one, in the workspace of
        :attr:`sandbox`.

        Any parent directories of the path that do not exist are created first.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.editor.write.WriteInput
        :returns: The path written.
        :rtype: ~tool_io.spec.tools.editor.write.WriteResult
        :raises OSError: If the sandbox does not grant write access to the path, the
            file has more than one hard link, the operating system denies access, or
            the symlinks of the path form a cycle.
        :raises PathTakenError: If the path is already taken by an entry that is
            not a regular file.
        :raises NotADirectory: If a parent path of the path is taken by an
            entry that is not a directory.
        """

        if arguments.path.exists() and not arguments.path.is_file():
            raise PathTakenError(path=arguments.path)

        try:
            arguments.path.parent.mkdir(parents=True, exist_ok=True)
            with self.sandbox.create_file(filepath=arguments.path) as file:
                file.write(arguments.content.encode(encoding="utf-8"))
            return WriteResult(path=arguments.path)
        except FileExistsError, NotADirectoryError:
            blocking: Path = next(
                (
                    parent
                    for parent in reversed(arguments.path.parents)
                    if parent.exists() and not parent.is_dir()
                ),
                arguments.path.parent,
            )
            raise NotADirectory(path=blocking)

    @override
    def search(self: Self, arguments: SearchInput) -> SearchResult:
        """
        Search the files in the workspace of :attr:`sandbox` whose paths match a
        glob for the lines that match a regular expression.

        Lines are numbered from 1, and columns and offsets count characters from
        0. Files that are not valid UTF-8 text are skipped.

        :param arguments: The arguments of the call.
        :type arguments: ~tool_io.spec.tools.editor.search.SearchInput
        :returns: The matches found, ordered by path, line, and position in the
            line, whether they were cut short at the limit, and the files
            skipped because the sandbox does not grant read access to them or
            they have more than one hard link.
        :rtype: ~tool_io.spec.tools.editor.search.SearchResult
        :raises OSError: If a file the glob matches is removed before it
            is searched.
        :raises InvalidPatternError: If the pattern is not a valid regular
            expression.
        """

        try:
            regex: re.Pattern[str] = re.compile(
                arguments.pattern,
                re.NOFLAG if arguments.case_sensitive else re.IGNORECASE,
            )
        except re.error:
            raise InvalidPatternError(pattern=arguments.pattern)

        budget: int = (
            MAX_MATCHES if arguments.limit == 0 else min(arguments.limit, MAX_MATCHES)
        )
        matches: list[SearchMatch] = []

        expansion: Expansion = self.sandbox.expand(
            arguments.glob, Access.READ, math.inf
        )
        denied: list[Path] = list(expansion.denied)

        for path in sorted(expansion.allowed):
            found: list[SearchMatch] = []
            start: int = 0

            try:
                with self.sandbox.open_binary(filepath=path) as file:
                    for index, raw in enumerate(file):
                        text: str = raw.decode(encoding="utf-8")
                        line: str = text.removesuffix("\n").removesuffix("\r")

                        for hit in regex.finditer(line):
                            found.append(
                                SearchMatch(
                                    path=path,
                                    location=SourceLocation(
                                        line=index + 1,
                                        column=hit.start(),
                                        offset=start + hit.start(),
                                    ),
                                    text=hit.group(),
                                )
                            )

                            if len(matches) + len(found) > budget:
                                return SearchResult(
                                    matches=(matches + found)[:budget],
                                    truncated=True,
                                    denied=sorted(denied),
                                )

                        start: int = start + len(text)
            except UnicodeDecodeError:
                continue
            except PermissionError:
                denied.append(path)
                continue

            matches: list[SearchMatch] = matches + found

        return SearchResult(matches=matches, truncated=False, denied=sorted(denied))
