# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class GrepBinaryFiles(StrEnum):
    BINARY = "binary"
    TEXT = "text"
    WITHOUT_MATCH = "without-match"


class GrepDirectories(StrEnum):
    READ = "read"
    RECURSE = "recurse"
    SKIP = "skip"


class GrepDevices(StrEnum):
    READ = "read"
    SKIP = "skip"


class GrepWhen(StrEnum):
    ALWAYS = "always"
    NEVER = "never"
    AUTO = "auto"


class GrepField(StrEnum):
    EXTENDED_REGEXP = "extended_regexp"
    """Patterns are extended regular expressions."""
    FIXED_STRINGS = "fixed_strings"
    """Patterns are strings."""
    BASIC_REGEXP = "basic_regexp"
    """Patterns are basic regular expressions."""
    PERL_REGEXP = "perl_regexp"
    """Patterns are Perl regular expressions."""
    REGEXP = "regexp"
    """Use these patterns for matching."""
    FILE = "file"
    """Take patterns from this file."""
    IGNORE_CASE = "ignore_case"
    """Ignore case distinctions in patterns and data, or do not ignore them when turned off."""
    WORD_REGEXP = "word_regexp"
    """Match only whole words."""
    LINE_REGEXP = "line_regexp"
    """Match only whole lines."""
    NULL_DATA = "null_data"
    """A data line ends in a 0 byte, not a newline."""
    NO_MESSAGES = "no_messages"
    """Suppress error messages."""
    INVERT_MATCH = "invert_match"
    """Select non-matching lines."""
    VERSION = "version"
    """Display version information and exit."""
    HELP = "help"
    """Display help and exit."""
    MAX_COUNT = "max_count"
    """Stop after this many selected lines."""
    BYTE_OFFSET = "byte_offset"
    """Print the byte offset with output lines."""
    LINE_NUMBER = "line_number"
    """Print the line number with output lines."""
    LINE_BUFFERED = "line_buffered"
    """Flush output on every line."""
    WITH_FILENAME = "with_filename"
    """Print the file name with output lines."""
    NO_FILENAME = "no_filename"
    """Suppress the file name prefix on output."""
    LABEL = "label"
    """Use this label as the standard input file name prefix."""
    ONLY_MATCHING = "only_matching"
    """Show only nonempty parts of lines that match."""
    QUIET = "quiet"
    """Suppress all normal output."""
    BINARY_FILES = "binary_files"
    """Assume that binary files are of this type."""
    TEXT = "text"
    """Equivalent to `--binary-files=text`."""
    BINARY_FILES_WITHOUT_MATCH = "binary_files_without_match"
    """Equivalent to `--binary-files=without-match`."""
    DIRECTORIES = "directories"
    """How to handle directories."""
    DEVICES = "devices"
    """How to handle devices, FIFOs and sockets."""
    RECURSIVE = "recursive"
    """Like `--directories=recurse`."""
    DEREFERENCE_RECURSIVE = "dereference_recursive"
    """Like `--recursive`, but follow all symbolic links."""
    INCLUDE = "include"
    """Search only files that match this file pattern."""
    EXCLUDE = "exclude"
    """Skip files that match this file pattern."""
    EXCLUDE_FROM = "exclude_from"
    """Skip files that match any file pattern from this file."""
    EXCLUDE_DIR = "exclude_dir"
    """Skip directories that match this file pattern."""
    FILES_WITHOUT_MATCH = "files_without_match"
    """Print only names of files with no selected lines."""
    FILES_WITH_MATCHES = "files_with_matches"
    """Print only names of files with selected lines."""
    COUNT = "count"
    """Print only a count of selected lines per file."""
    INITIAL_TAB = "initial_tab"
    """Make tabs line up."""
    NULL = "null"
    """Print a 0 byte after each file name."""
    BEFORE_CONTEXT = "before_context"
    """Print this many lines of leading context."""
    AFTER_CONTEXT = "after_context"
    """Print this many lines of trailing context."""
    CONTEXT = "context"
    """Print this many lines of output context."""
    GROUP_SEPARATOR = "group_separator"
    """Print this separator on a line between matches with context."""
    NO_GROUP_SEPARATOR = "no_group_separator"
    """Do not print a separator for matches with context."""
    COLOR = "color"
    """Use markers to highlight the matching strings when this condition holds."""
    BINARY = "binary"
    """Do not strip CR characters at the end of lines."""
    PATTERNS = "patterns"
    """The patterns to search for, separated by newlines. Absent when `-e`, `-f`, `--help` or `-V` is given."""
    FILES = "files"
    """The files to search. Standard input is searched when there are none, or the working directory with `-r`."""


@dataclass(kw_only=True)
class Grep:
    """Search files for lines that match patterns, as GNU `grep` does."""

    extended_regexp: bool = field(
        default=False,
        metadata={"long_names": ["--extended-regexp"], "short_names": ["-E"]},
    )
    """Patterns are extended regular expressions."""
    fixed_strings: bool = field(
        default=False,
        metadata={"long_names": ["--fixed-strings"], "short_names": ["-F"]},
    )
    """Patterns are strings."""
    basic_regexp: bool = field(
        default=False,
        metadata={"long_names": ["--basic-regexp"], "short_names": ["-G"]},
    )
    """Patterns are basic regular expressions."""
    perl_regexp: bool = field(
        default=False, metadata={"long_names": ["--perl-regexp"], "short_names": ["-P"]}
    )
    """Patterns are Perl regular expressions."""
    regexp: list[str] = field(
        metadata={"long_names": ["--regexp"], "short_names": ["-e"]}
    )
    """Use these patterns for matching."""
    file: list[Path] = field(metadata={"long_names": ["--file"], "short_names": ["-f"]})
    """Take patterns from this file."""
    ignore_case: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-case"],
            "short_names": ["-i"],
            "off_names": ["--no-ignore-case"],
        },
    )
    """Ignore case distinctions in patterns and data, or do not ignore them when turned off."""
    word_regexp: bool = field(
        default=False, metadata={"long_names": ["--word-regexp"], "short_names": ["-w"]}
    )
    """Match only whole words."""
    line_regexp: bool = field(
        default=False, metadata={"long_names": ["--line-regexp"], "short_names": ["-x"]}
    )
    """Match only whole lines."""
    null_data: bool = field(
        default=False, metadata={"long_names": ["--null-data"], "short_names": ["-z"]}
    )
    """A data line ends in a 0 byte, not a newline."""
    no_messages: bool = field(
        default=False, metadata={"long_names": ["--no-messages"], "short_names": ["-s"]}
    )
    """Suppress error messages."""
    invert_match: bool = field(
        default=False,
        metadata={"long_names": ["--invert-match"], "short_names": ["-v"]},
    )
    """Select non-matching lines."""
    version: bool = field(
        default=False, metadata={"long_names": ["--version"], "short_names": ["-V"]}
    )
    """Display version information and exit."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    max_count: int | None = field(
        default=None, metadata={"long_names": ["--max-count"], "short_names": ["-m"]}
    )
    """Stop after this many selected lines."""
    byte_offset: bool = field(
        default=False, metadata={"long_names": ["--byte-offset"], "short_names": ["-b"]}
    )
    """Print the byte offset with output lines."""
    line_number: bool = field(
        default=False, metadata={"long_names": ["--line-number"], "short_names": ["-n"]}
    )
    """Print the line number with output lines."""
    line_buffered: bool = field(
        default=False, metadata={"long_names": ["--line-buffered"]}
    )
    """Flush output on every line."""
    with_filename: bool = field(
        default=False,
        metadata={"long_names": ["--with-filename"], "short_names": ["-H"]},
    )
    """Print the file name with output lines."""
    no_filename: bool = field(
        default=False, metadata={"long_names": ["--no-filename"], "short_names": ["-h"]}
    )
    """Suppress the file name prefix on output."""
    label: str | None = field(default=None, metadata={"long_names": ["--label"]})
    """Use this label as the standard input file name prefix."""
    only_matching: bool = field(
        default=False,
        metadata={"long_names": ["--only-matching"], "short_names": ["-o"]},
    )
    """Show only nonempty parts of lines that match."""
    quiet: bool = field(
        default=False,
        metadata={"long_names": ["--quiet", "--silent"], "short_names": ["-q"]},
    )
    """Suppress all normal output."""
    binary_files: GrepBinaryFiles | None = field(
        default=None, metadata={"long_names": ["--binary-files"]}
    )
    """Assume that binary files are of this type."""
    text: bool = field(
        default=False, metadata={"long_names": ["--text"], "short_names": ["-a"]}
    )
    """Equivalent to `--binary-files=text`."""
    binary_files_without_match: bool = field(
        default=False, metadata={"short_names": ["-I"]}
    )
    """Equivalent to `--binary-files=without-match`."""
    directories: GrepDirectories | None = field(
        default=None, metadata={"long_names": ["--directories"], "short_names": ["-d"]}
    )
    """How to handle directories."""
    devices: GrepDevices | None = field(
        default=None, metadata={"long_names": ["--devices"], "short_names": ["-D"]}
    )
    """How to handle devices, FIFOs and sockets."""
    recursive: bool = field(
        default=False, metadata={"long_names": ["--recursive"], "short_names": ["-r"]}
    )
    """Like `--directories=recurse`."""
    dereference_recursive: bool = field(
        default=False,
        metadata={"long_names": ["--dereference-recursive"], "short_names": ["-R"]},
    )
    """Like `--recursive`, but follow all symbolic links."""
    include: list[str] = field(metadata={"long_names": ["--include"]})
    """Search only files that match this file pattern."""
    exclude: list[str] = field(metadata={"long_names": ["--exclude"]})
    """Skip files that match this file pattern."""
    exclude_from: list[Path] = field(metadata={"long_names": ["--exclude-from"]})
    """Skip files that match any file pattern from this file."""
    exclude_dir: list[str] = field(metadata={"long_names": ["--exclude-dir"]})
    """Skip directories that match this file pattern."""
    files_without_match: bool = field(
        default=False,
        metadata={"long_names": ["--files-without-match"], "short_names": ["-L"]},
    )
    """Print only names of files with no selected lines."""
    files_with_matches: bool = field(
        default=False,
        metadata={"long_names": ["--files-with-matches"], "short_names": ["-l"]},
    )
    """Print only names of files with selected lines."""
    count: bool = field(
        default=False, metadata={"long_names": ["--count"], "short_names": ["-c"]}
    )
    """Print only a count of selected lines per file."""
    initial_tab: bool = field(
        default=False, metadata={"long_names": ["--initial-tab"], "short_names": ["-T"]}
    )
    """Make tabs line up."""
    null: bool = field(
        default=False, metadata={"long_names": ["--null"], "short_names": ["-Z"]}
    )
    """Print a 0 byte after each file name."""
    before_context: int | None = field(
        default=None,
        metadata={"long_names": ["--before-context"], "short_names": ["-B"]},
    )
    """Print this many lines of leading context."""
    after_context: int | None = field(
        default=None,
        metadata={"long_names": ["--after-context"], "short_names": ["-A"]},
    )
    """Print this many lines of trailing context."""
    context: int | None = field(
        default=None, metadata={"long_names": ["--context"], "short_names": ["-C"]}
    )
    """Print this many lines of output context."""
    group_separator: str | None = field(
        default=None, metadata={"long_names": ["--group-separator"]}
    )
    """Print this separator on a line between matches with context."""
    no_group_separator: bool = field(
        default=False, metadata={"long_names": ["--no-group-separator"]}
    )
    """Do not print a separator for matches with context."""
    color: GrepWhen | None = field(
        default=None, metadata={"long_names": ["--color", "--colour"]}
    )
    """Use markers to highlight the matching strings when this condition holds."""
    binary: bool = field(
        default=False, metadata={"long_names": ["--binary"], "short_names": ["-U"]}
    )
    """Do not strip CR characters at the end of lines."""
    patterns: str | None = field(
        default=None, metadata={"unless": ["regexp", "file", "help", "version"]}
    )
    """The patterns to search for, separated by newlines. Absent when `-e`, `-f`, `--help` or `-V` is given."""
    files: list[Path]
    """The files to search. Standard input is searched when there are none, or the working directory with `-r`."""

    @staticmethod
    def access() -> dict[GrepField, Access]:
        return {
            GrepField.FILE: Access.READ,
            GrepField.EXCLUDE_FROM: Access.READ,
            GrepField.FILES: Access.READ,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "grep", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        for path in self.file:
            sandbox.check(path, Access.READ)
        for path in self.exclude_from:
            sandbox.check(path, Access.READ)
        for path in self.files:
            sandbox.check(path, Access.READ)

    def start(
        self: Self,
        sandbox: Sandbox,
        executable: Path,
        environment: dict[str, str],
        stdin: int,
        stdout: int,
        stderr: int,
    ) -> subprocess.Popen[bytes]:
        """Start this command in the root of the sandbox, without checking it."""
        return subprocess.Popen(
            ["grep", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
