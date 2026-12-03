# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class LsWhen(StrEnum):
    ALWAYS = "always"
    YES = "yes"
    FORCE = "force"
    NEVER = "never"
    NO = "no"
    NONE = "none"
    AUTO = "auto"
    TTY = "tty"
    IF_TTY = "if-tty"


class LsFormat(StrEnum):
    ACROSS = "across"
    COMMAS = "commas"
    HORIZONTAL = "horizontal"
    LONG = "long"
    SINGLE_COLUMN = "single-column"
    VERBOSE = "verbose"
    VERTICAL = "vertical"


class LsIndicatorStyle(StrEnum):
    NONE = "none"
    SLASH = "slash"
    FILE_TYPE = "file-type"
    CLASSIFY = "classify"


class LsQuotingStyle(StrEnum):
    LITERAL = "literal"
    LOCALE = "locale"
    SHELL = "shell"
    SHELL_ALWAYS = "shell-always"
    SHELL_ESCAPE = "shell-escape"
    SHELL_ESCAPE_ALWAYS = "shell-escape-always"
    C = "c"
    ESCAPE = "escape"


class LsSort(StrEnum):
    NONE = "none"
    SIZE = "size"
    TIME = "time"
    VERSION = "version"
    EXTENSION = "extension"
    NAME = "name"
    WIDTH = "width"


class LsTime(StrEnum):
    ATIME = "atime"
    ACCESS = "access"
    USE = "use"
    CTIME = "ctime"
    STATUS = "status"
    MTIME = "mtime"
    MODIFICATION = "modification"
    BIRTH = "birth"
    CREATION = "creation"


class LsField(StrEnum):
    ALL = "all"
    """Do not ignore entries starting with `.`."""
    ALMOST_ALL = "almost_all"
    """Do not list implied `.` and `..`."""
    AUTHOR = "author"
    """With `-l`, print the author of each file."""
    ESCAPE = "escape"
    """Print C-style escapes for nongraphic characters."""
    BLOCK_SIZE = "block_size"
    """With `-l`, scale sizes by this size when printing them."""
    IGNORE_BACKUPS = "ignore_backups"
    """Do not list implied entries ending with `~`."""
    CHANGE_TIME = "change_time"
    """Sort by, or show, the time of last change of file status information."""
    COLUMNS = "columns"
    """List entries by columns."""
    COLOR = "color"
    """Color the output when this condition holds."""
    DIRECTORY = "directory"
    """List directories themselves, not their contents."""
    DIRED = "dired"
    """Generate output designed for Emacs' dired mode."""
    UNSORTED_ALL = "unsorted_all"
    """Same as `-a -U`."""
    CLASSIFY = "classify"
    """Append an indicator (one of `*/=>@|`) to entries."""
    CLASSIFY_WHEN = "classify_when"
    """Append an indicator (one of `*/=>@|`) to entries when this condition holds."""
    FILE_TYPE = "file_type"
    """Like `--classify`, except do not append `*`."""
    FORMAT = "format"
    """Print across (`-x`), with commas (`-m`), horizontal (`-x`), long (`-l`), single-column (`-1`), verbose (`-l`) or vertical (`-C`)."""
    FULL_TIME = "full_time"
    """Like `-l --time-style=full-iso`."""
    LONG_WITHOUT_OWNER = "long_without_owner"
    """Like `-l`, but do not list the owner."""
    GROUP_DIRECTORIES_FIRST = "group_directories_first"
    """Group directories before files."""
    NO_GROUP = "no_group"
    """In a long listing, do not print group names."""
    HUMAN_READABLE = "human_readable"
    """With `-l` and `-s`, print sizes like 1K 234M 2G."""
    SI = "si"
    """Like `--human-readable`, but use powers of 1000, not 1024."""
    DEREFERENCE_COMMAND_LINE = "dereference_command_line"
    """Follow symbolic links listed on the command line."""
    DEREFERENCE_COMMAND_LINE_SYMLINK_TO_DIR = "dereference_command_line_symlink_to_dir"
    """Follow each command line symbolic link that points to a directory."""
    HIDE = "hide"
    """Do not list implied entries matching this shell pattern. Overridden by `-a` or `-A`."""
    HYPERLINK = "hyperlink"
    """Hyperlink file names when this condition holds."""
    INDICATOR_STYLE = "indicator_style"
    """Append an indicator with this style to entry names: none, slash (`-p`), file-type (`--file-type`) or classify (`-F`)."""
    INODE = "inode"
    """Print the index number of each file."""
    IGNORE = "ignore"
    """Do not list implied entries matching this shell pattern."""
    KIBIBYTES = "kibibytes"
    """Default to 1024-byte blocks for file system usage."""
    LONG = "long"
    """Use a long listing format."""
    DEREFERENCE = "dereference"
    """When showing file information for a symbolic link, show information for the file the link references."""
    COMMAS = "commas"
    """Fill width with a comma-separated list of entries."""
    NUMERIC_UID_GID = "numeric_uid_gid"
    """Like `-l`, but list numeric user and group IDs."""
    LITERAL = "literal"
    """Print entry names without quoting."""
    LONG_WITHOUT_GROUP = "long_without_group"
    """Like `-l`, but do not list group information."""
    INDICATOR_SLASH = "indicator_slash"
    """Append `/` to directories."""
    HIDE_CONTROL_CHARS = "hide_control_chars"
    """Print `?` instead of nongraphic characters."""
    SHOW_CONTROL_CHARS = "show_control_chars"
    """Show nongraphic characters as-is."""
    QUOTE_NAME = "quote_name"
    """Enclose entry names in double quotes."""
    QUOTING_STYLE = "quoting_style"
    """Use this quoting style for entry names."""
    REVERSE = "reverse"
    """Reverse order while sorting."""
    RECURSIVE = "recursive"
    """List subdirectories recursively."""
    SIZE = "size"
    """Print the allocated size of each file, in blocks."""
    SORT_BY_SIZE = "sort_by_size"
    """Sort by file size, largest first."""
    SORT = "sort"
    """Sort by this word instead of name: none (`-U`), size (`-S`), time (`-t`), version (`-v`), extension (`-X`), name or width."""
    TIME = "time"
    """Select which timestamp is used to display or sort."""
    TIME_STYLE = "time_style"
    """The time and date format with `-l`."""
    SORT_BY_TIME = "sort_by_time"
    """Sort by time, newest first."""
    TABSIZE = "tabsize"
    """Assume tab stops at each of this many columns instead of 8."""
    ACCESS_TIME = "access_time"
    """Sort by, or show, access time."""
    UNSORTED = "unsorted"
    """Do not sort directory entries."""
    SORT_BY_VERSION = "sort_by_version"
    """Natural sort of version numbers within text."""
    WIDTH = "width"
    """Set the output width to this many columns. 0 means no limit."""
    ACROSS = "across"
    """List entries by lines instead of by columns."""
    SORT_BY_EXTENSION = "sort_by_extension"
    """Sort alphabetically by entry extension."""
    CONTEXT = "context"
    """Print any security context of each file."""
    ZERO = "zero"
    """End each output line with NUL, not newline."""
    ONE_PER_LINE = "one_per_line"
    """List one file per line."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    FILES = "files"
    """The files to list. The current directory is listed when there are none."""


@dataclass(kw_only=True)
class Ls:
    """List information about files, as GNU coreutils `ls` does."""

    all: bool = field(
        default=False, metadata={"long_names": ["--all"], "short_names": ["-a"]}
    )
    """Do not ignore entries starting with `.`."""
    almost_all: bool = field(
        default=False, metadata={"long_names": ["--almost-all"], "short_names": ["-A"]}
    )
    """Do not list implied `.` and `..`."""
    author: bool = field(default=False, metadata={"long_names": ["--author"]})
    """With `-l`, print the author of each file."""
    escape: bool = field(
        default=False, metadata={"long_names": ["--escape"], "short_names": ["-b"]}
    )
    """Print C-style escapes for nongraphic characters."""
    block_size: str | None = field(
        default=None, metadata={"long_names": ["--block-size"]}
    )
    """With `-l`, scale sizes by this size when printing them."""
    ignore_backups: bool = field(
        default=False,
        metadata={"long_names": ["--ignore-backups"], "short_names": ["-B"]},
    )
    """Do not list implied entries ending with `~`."""
    change_time: bool = field(default=False, metadata={"short_names": ["-c"]})
    """Sort by, or show, the time of last change of file status information."""
    columns: bool = field(default=False, metadata={"short_names": ["-C"]})
    """List entries by columns."""
    color: LsWhen | None = field(default=None, metadata={"long_names": ["--color"]})
    """Color the output when this condition holds."""
    directory: bool = field(
        default=False, metadata={"long_names": ["--directory"], "short_names": ["-d"]}
    )
    """List directories themselves, not their contents."""
    dired: bool = field(
        default=False, metadata={"long_names": ["--dired"], "short_names": ["-D"]}
    )
    """Generate output designed for Emacs' dired mode."""
    unsorted_all: bool = field(default=False, metadata={"short_names": ["-f"]})
    """Same as `-a -U`."""
    classify: bool = field(default=False, metadata={"short_names": ["-F"]})
    """Append an indicator (one of `*/=>@|`) to entries."""
    classify_when: LsWhen | None = field(
        default=None, metadata={"long_names": ["--classify"]}
    )
    """Append an indicator (one of `*/=>@|`) to entries when this condition holds."""
    file_type: bool = field(default=False, metadata={"long_names": ["--file-type"]})
    """Like `--classify`, except do not append `*`."""
    format: LsFormat | None = field(default=None, metadata={"long_names": ["--format"]})
    """Print across (`-x`), with commas (`-m`), horizontal (`-x`), long (`-l`), single-column (`-1`), verbose (`-l`) or vertical (`-C`)."""
    full_time: bool = field(default=False, metadata={"long_names": ["--full-time"]})
    """Like `-l --time-style=full-iso`."""
    long_without_owner: bool = field(default=False, metadata={"short_names": ["-g"]})
    """Like `-l`, but do not list the owner."""
    group_directories_first: bool = field(
        default=False, metadata={"long_names": ["--group-directories-first"]}
    )
    """Group directories before files."""
    no_group: bool = field(
        default=False, metadata={"long_names": ["--no-group"], "short_names": ["-G"]}
    )
    """In a long listing, do not print group names."""
    human_readable: bool = field(
        default=False,
        metadata={"long_names": ["--human-readable"], "short_names": ["-h"]},
    )
    """With `-l` and `-s`, print sizes like 1K 234M 2G."""
    si: bool = field(default=False, metadata={"long_names": ["--si"]})
    """Like `--human-readable`, but use powers of 1000, not 1024."""
    dereference_command_line: bool = field(
        default=False,
        metadata={"long_names": ["--dereference-command-line"], "short_names": ["-H"]},
    )
    """Follow symbolic links listed on the command line."""
    dereference_command_line_symlink_to_dir: bool = field(
        default=False,
        metadata={"long_names": ["--dereference-command-line-symlink-to-dir"]},
    )
    """Follow each command line symbolic link that points to a directory."""
    hide: list[str] = field(metadata={"long_names": ["--hide"]})
    """Do not list implied entries matching this shell pattern. Overridden by `-a` or `-A`."""
    hyperlink: LsWhen | None = field(
        default=None, metadata={"long_names": ["--hyperlink"]}
    )
    """Hyperlink file names when this condition holds."""
    indicator_style: LsIndicatorStyle | None = field(
        default=None, metadata={"long_names": ["--indicator-style"]}
    )
    """Append an indicator with this style to entry names: none, slash (`-p`), file-type (`--file-type`) or classify (`-F`)."""
    inode: bool = field(
        default=False, metadata={"long_names": ["--inode"], "short_names": ["-i"]}
    )
    """Print the index number of each file."""
    ignore: list[str] = field(
        metadata={"long_names": ["--ignore"], "short_names": ["-I"]}
    )
    """Do not list implied entries matching this shell pattern."""
    kibibytes: bool = field(
        default=False, metadata={"long_names": ["--kibibytes"], "short_names": ["-k"]}
    )
    """Default to 1024-byte blocks for file system usage."""
    long: bool = field(default=False, metadata={"short_names": ["-l"]})
    """Use a long listing format."""
    dereference: bool = field(
        default=False, metadata={"long_names": ["--dereference"], "short_names": ["-L"]}
    )
    """When showing file information for a symbolic link, show information for the file the link references."""
    commas: bool = field(default=False, metadata={"short_names": ["-m"]})
    """Fill width with a comma-separated list of entries."""
    numeric_uid_gid: bool = field(
        default=False,
        metadata={"long_names": ["--numeric-uid-gid"], "short_names": ["-n"]},
    )
    """Like `-l`, but list numeric user and group IDs."""
    literal: bool = field(
        default=False, metadata={"long_names": ["--literal"], "short_names": ["-N"]}
    )
    """Print entry names without quoting."""
    long_without_group: bool = field(default=False, metadata={"short_names": ["-o"]})
    """Like `-l`, but do not list group information."""
    indicator_slash: bool = field(default=False, metadata={"short_names": ["-p"]})
    """Append `/` to directories."""
    hide_control_chars: bool = field(
        default=False,
        metadata={"long_names": ["--hide-control-chars"], "short_names": ["-q"]},
    )
    """Print `?` instead of nongraphic characters."""
    show_control_chars: bool = field(
        default=False, metadata={"long_names": ["--show-control-chars"]}
    )
    """Show nongraphic characters as-is."""
    quote_name: bool = field(
        default=False, metadata={"long_names": ["--quote-name"], "short_names": ["-Q"]}
    )
    """Enclose entry names in double quotes."""
    quoting_style: LsQuotingStyle | None = field(
        default=None, metadata={"long_names": ["--quoting-style"]}
    )
    """Use this quoting style for entry names."""
    reverse: bool = field(
        default=False, metadata={"long_names": ["--reverse"], "short_names": ["-r"]}
    )
    """Reverse order while sorting."""
    recursive: bool = field(
        default=False, metadata={"long_names": ["--recursive"], "short_names": ["-R"]}
    )
    """List subdirectories recursively."""
    size: bool = field(
        default=False, metadata={"long_names": ["--size"], "short_names": ["-s"]}
    )
    """Print the allocated size of each file, in blocks."""
    sort_by_size: bool = field(default=False, metadata={"short_names": ["-S"]})
    """Sort by file size, largest first."""
    sort: LsSort | None = field(default=None, metadata={"long_names": ["--sort"]})
    """Sort by this word instead of name: none (`-U`), size (`-S`), time (`-t`), version (`-v`), extension (`-X`), name or width."""
    time: LsTime | None = field(default=None, metadata={"long_names": ["--time"]})
    """Select which timestamp is used to display or sort."""
    time_style: str | None = field(
        default=None, metadata={"long_names": ["--time-style"]}
    )
    """The time and date format with `-l`."""
    sort_by_time: bool = field(default=False, metadata={"short_names": ["-t"]})
    """Sort by time, newest first."""
    tabsize: int | None = field(
        default=None, metadata={"long_names": ["--tabsize"], "short_names": ["-T"]}
    )
    """Assume tab stops at each of this many columns instead of 8."""
    access_time: bool = field(default=False, metadata={"short_names": ["-u"]})
    """Sort by, or show, access time."""
    unsorted: bool = field(default=False, metadata={"short_names": ["-U"]})
    """Do not sort directory entries."""
    sort_by_version: bool = field(default=False, metadata={"short_names": ["-v"]})
    """Natural sort of version numbers within text."""
    width: int | None = field(
        default=None, metadata={"long_names": ["--width"], "short_names": ["-w"]}
    )
    """Set the output width to this many columns. 0 means no limit."""
    across: bool = field(default=False, metadata={"short_names": ["-x"]})
    """List entries by lines instead of by columns."""
    sort_by_extension: bool = field(default=False, metadata={"short_names": ["-X"]})
    """Sort alphabetically by entry extension."""
    context: bool = field(
        default=False, metadata={"long_names": ["--context"], "short_names": ["-Z"]}
    )
    """Print any security context of each file."""
    zero: bool = field(default=False, metadata={"long_names": ["--zero"]})
    """End each output line with NUL, not newline."""
    one_per_line: bool = field(default=False, metadata={"short_names": ["-1"]})
    """List one file per line."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    files: list[Path]
    """The files to list. The current directory is listed when there are none."""

    @staticmethod
    def access() -> dict[LsField, Access]:
        return {
            LsField.FILES: Access.READ,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "ls", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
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
            ["ls", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
