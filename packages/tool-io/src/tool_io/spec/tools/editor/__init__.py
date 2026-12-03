# Generated from TypeSpec. Do not edit.

from abc import abstractmethod
from collections.abc import Callable
from dataclasses import replace
from enum import StrEnum
from functools import wraps
from typing import Any, ClassVar, Self, override

from sandbox import Sandbox
from sandbox.spec import Access

from ...errors import InvalidInput, NotText, OutOfRangeError
from ...runtime.tool import Tool
from .read import ReadInput, ReadInputField, ReadResult
from .search import SearchError, SearchInput, SearchInputField, SearchResult
from .update import UpdateError, UpdateInput, UpdateInputField, UpdateResult
from .write import WriteError, WriteInput, WriteInputField, WriteResult


class EditorOp(StrEnum):
    READ = "read"
    """Read a range of text from a text file in the workspace."""
    UPDATE = "update"
    """Replace exact text in a text file in the workspace."""
    WRITE = "write"
    """Create a text file, or replace all of the text in one, in the workspace."""
    SEARCH = "search"
    """Search the files in the workspace whose paths match a glob for the lines that match a regular expression."""


class Editor(Tool[EditorOp, ReadResult | UpdateResult | WriteResult | SearchResult]):
    """Reads, searches, writes, and replaces text in text files in the workspace."""

    ERRORS: ClassVar[tuple[type[Exception], ...]] = (
        OSError,
        NotText,
        OutOfRangeError,
        UpdateError,
        WriteError,
        SearchError,
        InvalidInput,
    )

    def __init__(self: Self, sandbox: Sandbox) -> None:
        self.sandbox: Sandbox = sandbox

    @staticmethod
    def access() -> dict[
        EditorOp,
        dict[ReadInputField, Access]
        | dict[UpdateInputField, Access]
        | dict[WriteInputField, Access]
        | dict[SearchInputField, Access],
    ]:
        return {
            EditorOp.READ: ReadInput.access(),
            EditorOp.UPDATE: UpdateInput.access(),
            EditorOp.WRITE: WriteInput.access(),
            EditorOp.SEARCH: SearchInput.access(),
        }

    @staticmethod
    @override
    def ops() -> type[EditorOp]:
        return EditorOp

    @staticmethod
    @override
    def message_schema() -> list[dict[str, Any]]:
        return [
            {
                "name": "read",
                "description": "Read a range of text from a text file in the workspace.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path of the file to read. A relative path is resolved against the workspace root.",
                        },
                        "offset": {
                            "type": "integer",
                            "description": "Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters.",
                            "default": 0,
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it.",
                            "default": 0,
                        },
                    },
                    "required": [
                        "path",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "name": "update",
                "description": "Replace exact text in a text file in the workspace.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path of the file to update. A relative path is resolved against the workspace root. The file is read and rewritten in full, however large it is.",
                        },
                        "old_string": {
                            "type": "string",
                            "description": "The exact text to replace, matched character for character, including whitespace and indentation.",
                        },
                        "new_string": {
                            "type": "string",
                            "description": "The text to put in place of `old_string`. Must differ from `old_string`.",
                        },
                        "span": {
                            "type": "object",
                            "description": "The range of the file to update over, as in the `span` of a read. Only occurrences of `old_string` that lie wholly inside it are replaced. The whole file is updated over when omitted.",
                            "properties": {
                                "start": {
                                    "type": "object",
                                    "description": "Position of the first character in the span.",
                                    "properties": {
                                        "line": {
                                            "type": "integer",
                                            "description": "Line number of the line the position is in, counting from 1.",
                                        },
                                        "column": {
                                            "type": "integer",
                                            "description": "Position in the line, counting characters from 0.",
                                        },
                                        "offset": {
                                            "type": "integer",
                                            "description": "Position in the file, counting characters from 0, including line endings.",
                                        },
                                    },
                                    "required": [
                                        "line",
                                        "column",
                                        "offset",
                                    ],
                                    "additionalProperties": False,
                                },
                                "end": {
                                    "type": "object",
                                    "description": "Position one past the last character in the span.",
                                    "properties": {
                                        "line": {
                                            "type": "integer",
                                            "description": "Line number of the line the position is in, counting from 1.",
                                        },
                                        "column": {
                                            "type": "integer",
                                            "description": "Position in the line, counting characters from 0.",
                                        },
                                        "offset": {
                                            "type": "integer",
                                            "description": "Position in the file, counting characters from 0, including line endings.",
                                        },
                                    },
                                    "required": [
                                        "line",
                                        "column",
                                        "offset",
                                    ],
                                    "additionalProperties": False,
                                },
                            },
                            "required": [
                                "start",
                                "end",
                            ],
                            "additionalProperties": False,
                        },
                    },
                    "required": [
                        "path",
                        "old_string",
                        "new_string",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "name": "write",
                "description": "Create a text file, or replace all of the text in one, in the workspace.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path of the file to write. A relative path is resolved against the workspace root.",
                        },
                        "content": {
                            "type": "string",
                            "description": "The full text to write to the file.",
                        },
                    },
                    "required": [
                        "path",
                        "content",
                    ],
                    "additionalProperties": False,
                },
            },
            {
                "name": "search",
                "description": "Search the files in the workspace whose paths match a glob for the lines that match a regular expression.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "glob": {
                            "type": "string",
                            "description": "Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names.",
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Regular expression matched against each line of each file searched.",
                        },
                        "case_sensitive": {
                            "type": "boolean",
                            "description": "Whether `pattern` matches letters only in the same case.",
                            "default": False,
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Most matches to return. The default value 0 means no limit.",
                            "default": 0,
                        },
                    },
                    "required": [
                        "glob",
                        "pattern",
                    ],
                    "additionalProperties": False,
                },
            },
        ]

    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "read" in cls.__dict__ and not getattr(
            cls.__dict__["read"], "__isabstractmethod__", False
        ):
            setattr(cls, "read", check_read(cls.__dict__["read"]))
        if "update" in cls.__dict__ and not getattr(
            cls.__dict__["update"], "__isabstractmethod__", False
        ):
            setattr(cls, "update", check_update(cls.__dict__["update"]))
        if "write" in cls.__dict__ and not getattr(
            cls.__dict__["write"], "__isabstractmethod__", False
        ):
            setattr(cls, "write", check_write(cls.__dict__["write"]))

    @abstractmethod
    def read(self: Self, arguments: ReadInput) -> ReadResult:
        """Read a range of text from a text file in the workspace."""

    @abstractmethod
    def update(self: Self, arguments: UpdateInput) -> UpdateResult:
        """Replace exact text in a text file in the workspace."""

    @abstractmethod
    def write(self: Self, arguments: WriteInput) -> WriteResult:
        """Create a text file, or replace all of the text in one, in the workspace."""

    @abstractmethod
    def search(self: Self, arguments: SearchInput) -> SearchResult:
        """Search the files in the workspace whose paths match a glob for the lines that match a regular expression."""

    @override
    def dispatch(
        self: Self, op: EditorOp, data: dict[str, object]
    ) -> ReadResult | UpdateResult | WriteResult | SearchResult:
        match op:
            case EditorOp.READ:
                return self.read(ReadInput.parse(data))
            case EditorOp.UPDATE:
                return self.update(UpdateInput.parse(data))
            case EditorOp.WRITE:
                return self.write(WriteInput.parse(data))
            case EditorOp.SEARCH:
                return self.search(SearchInput.parse(data))

    @override
    def call(self: Self, name: str, data: dict[str, object]) -> dict[str, object]:
        return self.dispatch(EditorOp(name), data).unstructure()


def check_read(
    read: Callable[[Editor, ReadInput], ReadResult],
) -> Callable[[Editor, ReadInput], ReadResult]:
    @wraps(read)
    def checked(self: Editor, arguments: ReadInput) -> ReadResult:
        if not isinstance(arguments, ReadInput):
            return read(self, arguments)
        resolved: ReadInput = replace(
            arguments, path=self.sandbox.check(arguments.path, Access.READ)
        )
        return read(self, resolved)

    return checked


def check_update(
    update: Callable[[Editor, UpdateInput], UpdateResult],
) -> Callable[[Editor, UpdateInput], UpdateResult]:
    @wraps(update)
    def checked(self: Editor, arguments: UpdateInput) -> UpdateResult:
        if not isinstance(arguments, UpdateInput):
            return update(self, arguments)
        resolved: UpdateInput = replace(
            arguments, path=self.sandbox.check(arguments.path, Access.WRITE)
        )
        return update(self, resolved)

    return checked


def check_write(
    write: Callable[[Editor, WriteInput], WriteResult],
) -> Callable[[Editor, WriteInput], WriteResult]:
    @wraps(write)
    def checked(self: Editor, arguments: WriteInput) -> WriteResult:
        if not isinstance(arguments, WriteInput):
            return write(self, arguments)
        resolved: WriteInput = replace(
            arguments, path=self.sandbox.check(arguments.path, Access.WRITE)
        )
        return write(self, resolved)

    return checked
