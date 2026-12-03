# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class RgEngine(StrEnum):
    DEFAULT = "default"
    PCRE2 = "pcre2"
    AUTO = "auto"


class RgColor(StrEnum):
    NEVER = "never"
    AUTO = "auto"
    ALWAYS = "always"
    ANSI = "ansi"


class RgSort(StrEnum):
    NONE = "none"
    PATH = "path"
    MODIFIED = "modified"
    ACCESSED = "accessed"
    CREATED = "created"


class RgGenerate(StrEnum):
    MAN = "man"
    COMPLETE_BASH = "complete-bash"
    COMPLETE_ZSH = "complete-zsh"
    COMPLETE_FISH = "complete-fish"
    COMPLETE_POWERSHELL = "complete-powershell"


class RgField(StrEnum):
    REGEXP = "regexp"
    """A pattern to search for."""
    FILE = "file"
    """Search for patterns from this file."""
    PRE = "pre"
    """Search the output of this command for each path."""
    NO_PRE = "no_pre"
    """Disable a previous `--pre`."""
    PRE_GLOB = "pre_glob"
    """Include or exclude files from a preprocessor."""
    SEARCH_ZIP = "search_zip"
    """Search in compressed files."""
    CASE_SENSITIVE = "case_sensitive"
    """Search case sensitively."""
    CRLF = "crlf"
    """Use CRLF line terminators."""
    DFA_SIZE_LIMIT = "dfa_size_limit"
    """The upper size limit of the regex DFA, as a number with an optional `K`, `M` or `G` suffix."""
    ENCODING = "encoding"
    """Specify the text encoding of files to search."""
    NO_ENCODING = "no_encoding"
    """Disable a previous `--encoding`."""
    ENGINE = "engine"
    """Specify which regex engine to use."""
    FIXED_STRINGS = "fixed_strings"
    """Treat all patterns as literals."""
    IGNORE_CASE = "ignore_case"
    """Case insensitive search."""
    INVERT_MATCH = "invert_match"
    """Invert matching."""
    LINE_REGEXP = "line_regexp"
    """Show matches surrounded by line boundaries."""
    MAX_COUNT = "max_count"
    """Limit the number of matching lines per file."""
    MMAP = "mmap"
    """Search with memory maps when possible."""
    MULTILINE = "multiline"
    """Enable searching across multiple lines."""
    MULTILINE_DOTALL = "multiline_dotall"
    """Make `.` match line terminators."""
    UNICODE = "unicode"
    """Disable Unicode mode when turned off."""
    NULL_DATA = "null_data"
    """Use NUL as a line terminator."""
    PCRE2 = "pcre2"
    """Enable PCRE2 matching."""
    REGEX_SIZE_LIMIT = "regex_size_limit"
    """The size limit of the compiled regex, as a number with an optional `K`, `M` or `G` suffix."""
    SMART_CASE = "smart_case"
    """Search case insensitively if the pattern is all lowercase, and case sensitively otherwise."""
    STOP_ON_NONMATCH = "stop_on_nonmatch"
    """Stop searching a file after a non-matching line that follows a match."""
    TEXT = "text"
    """Search binary files as if they were text."""
    THREADS = "threads"
    """Set the approximate number of threads to use."""
    WORD_REGEXP = "word_regexp"
    """Show matches surrounded by word boundaries."""
    AUTO_HYBRID_REGEX = "auto_hybrid_regex"
    """Deprecated. Use PCRE2 if appropriate."""
    PCRE2_UNICODE = "pcre2_unicode"
    """Deprecated. Disable Unicode mode for PCRE2 when turned off."""
    BINARY = "binary"
    """Search binary files."""
    FOLLOW = "follow"
    """Follow symbolic links."""
    GLOB = "glob"
    """Include or exclude file paths that match this glob."""
    GLOB_CASE_INSENSITIVE = "glob_case_insensitive"
    """Process all glob patterns case insensitively."""
    HIDDEN = "hidden"
    """Search hidden files and directories."""
    IGLOB = "iglob"
    """Include or exclude file paths that match this glob, case insensitively."""
    IGNORE_FILE = "ignore_file"
    """Specify additional ignore files."""
    IGNORE_FILE_CASE_INSENSITIVE = "ignore_file_case_insensitive"
    """Process ignore files case insensitively."""
    MAX_DEPTH = "max_depth"
    """Descend at most this many directories."""
    MAX_FILESIZE = "max_filesize"
    """Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix."""
    IGNORE = "ignore"
    """Do not use ignore files when turned off."""
    IGNORE_DOT = "ignore_dot"
    """Do not use `.ignore` or `.rgignore` files when turned off."""
    IGNORE_EXCLUDE = "ignore_exclude"
    """Do not use local exclusion files when turned off."""
    IGNORE_FILES = "ignore_files"
    """Do not use `--ignore-file` arguments when turned off."""
    IGNORE_GLOBAL = "ignore_global"
    """Do not use global ignore files when turned off."""
    IGNORE_PARENT = "ignore_parent"
    """Do not use ignore files in parent directories when turned off."""
    IGNORE_VCS = "ignore_vcs"
    """Do not use ignore files from source control when turned off."""
    REQUIRE_GIT = "require_git"
    """Use `.gitignore` outside of git repositories when turned off."""
    ONE_FILE_SYSTEM = "one_file_system"
    """Skip directories on other file systems."""
    FILE_TYPE = "file_type"
    """Only search files matching this type."""
    FILE_TYPE_NOT = "file_type_not"
    """Do not search files matching this type."""
    TYPE_ADD = "type_add"
    """Add a new glob for a file type."""
    TYPE_CLEAR = "type_clear"
    """Clear globs for a file type."""
    UNRESTRICTED = "unrestricted"
    """Reduce the level of smart filtering. May be given up to three times."""
    AFTER_CONTEXT = "after_context"
    """Show this many lines after each match."""
    BEFORE_CONTEXT = "before_context"
    """Show this many lines before each match."""
    BLOCK_BUFFERED = "block_buffered"
    """Force block buffering."""
    BYTE_OFFSET = "byte_offset"
    """Print the byte offset for each matching line."""
    COLOR = "color"
    """When to use color."""
    COLORS = "colors"
    """Configure color settings and styles."""
    COLUMN = "column"
    """Show column numbers."""
    CONTEXT = "context"
    """Show this many lines before and after each match."""
    CONTEXT_SEPARATOR = "context_separator"
    """Set the separator for contextual chunks."""
    NO_CONTEXT_SEPARATOR = "no_context_separator"
    """Do not print a separator for contextual chunks."""
    FIELD_CONTEXT_SEPARATOR = "field_context_separator"
    """Set the field context separator."""
    FIELD_MATCH_SEPARATOR = "field_match_separator"
    """Set the field match separator."""
    HEADING = "heading"
    """Print matches grouped by each file."""
    HELP = "help"
    """Show help output."""
    HOSTNAME_BIN = "hostname_bin"
    """Run this program to get this system's hostname."""
    HYPERLINK_FORMAT = "hyperlink_format"
    """Set the format of hyperlinks."""
    INCLUDE_ZERO = "include_zero"
    """Include zero matches in summary output."""
    LINE_BUFFERED = "line_buffered"
    """Force line buffering."""
    LINE_NUMBER = "line_number"
    """Show line numbers, or suppress them when turned off."""
    MAX_COLUMNS = "max_columns"
    """Omit lines longer than this many bytes."""
    MAX_COLUMNS_PREVIEW = "max_columns_preview"
    """Show a preview for lines exceeding the `--max-columns` limit."""
    NULL = "null"
    """Print a NUL byte after file paths."""
    ONLY_MATCHING = "only_matching"
    """Print only matched parts of a line."""
    PATH_SEPARATOR = "path_separator"
    """Set the path separator for printing paths."""
    PASSTHRU = "passthru"
    """Print both matching and non-matching lines."""
    PRETTY = "pretty"
    """Alias for `--color=always --heading --line-number`."""
    QUIET = "quiet"
    """Do not print anything to stdout."""
    REPLACE = "replace"
    """Replace matches with this text."""
    SORT = "sort"
    """Sort results in ascending order."""
    SORTR = "sortr"
    """Sort results in descending order."""
    TRIM = "trim"
    """Trim prefix whitespace from matches."""
    VIMGREP = "vimgrep"
    """Print results in a vim compatible format."""
    WITH_FILENAME = "with_filename"
    """Print the file path with each matching line, or never print it when turned off."""
    SORT_FILES = "sort_files"
    """Deprecated. Sort results by file path."""
    COUNT = "count"
    """Show the count of matching lines for each file."""
    COUNT_MATCHES = "count_matches"
    """Show the count of every match for each file."""
    FILES_WITH_MATCHES = "files_with_matches"
    """Print the paths with at least one match."""
    FILES_WITHOUT_MATCH = "files_without_match"
    """Print the paths that contain zero matches."""
    JSON = "json"
    """Show search results in a JSON Lines format."""
    DEBUG = "debug"
    """Show debug messages."""
    IGNORE_MESSAGES = "ignore_messages"
    """Suppress gitignore parse error messages when turned off."""
    MESSAGES = "messages"
    """Suppress some error messages when turned off."""
    STATS = "stats"
    """Print statistics about the search."""
    TRACE = "trace"
    """Show trace messages."""
    FILES = "files"
    """Print each file that would be searched, without searching."""
    GENERATE = "generate"
    """Generate a man page or a completion script and exit."""
    NO_CONFIG = "no_config"
    """Never read configuration files."""
    PCRE2_VERSION = "pcre2_version"
    """Print the version of PCRE2 that ripgrep uses."""
    TYPE_LIST = "type_list"
    """Show all supported file types."""
    VERSION = "version"
    """Print ripgrep's version."""
    PATTERN = "pattern"
    """The regular expression to search for. Absent when `-e`, `-f`, `--files`, `--type-list`, `--generate`, `--pcre2-version`, `-h` or `-V` is given."""
    PATHS = "paths"
    """The files or directories to search. The current directory is searched when there are none."""


@dataclass(kw_only=True)
class Rg:
    """Recursively search the current directory for lines matching a pattern, as ripgrep's `rg` does."""

    regexp: list[str] = field(
        metadata={"long_names": ["--regexp"], "short_names": ["-e"]}
    )
    """A pattern to search for."""
    file: list[Path] = field(metadata={"long_names": ["--file"], "short_names": ["-f"]})
    """Search for patterns from this file."""
    pre: str | None = field(default=None, metadata={"long_names": ["--pre"]})
    """Search the output of this command for each path."""
    no_pre: bool = field(default=False, metadata={"long_names": ["--no-pre"]})
    """Disable a previous `--pre`."""
    pre_glob: list[str] = field(metadata={"long_names": ["--pre-glob"]})
    """Include or exclude files from a preprocessor."""
    search_zip: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--search-zip"],
            "short_names": ["-z"],
            "off_names": ["--no-search-zip"],
        },
    )
    """Search in compressed files."""
    case_sensitive: bool = field(
        default=False,
        metadata={"long_names": ["--case-sensitive"], "short_names": ["-s"]},
    )
    """Search case sensitively."""
    crlf: bool | None = field(
        default=None, metadata={"long_names": ["--crlf"], "off_names": ["--no-crlf"]}
    )
    """Use CRLF line terminators."""
    dfa_size_limit: str | None = field(
        default=None, metadata={"long_names": ["--dfa-size-limit"]}
    )
    """The upper size limit of the regex DFA, as a number with an optional `K`, `M` or `G` suffix."""
    encoding: str | None = field(
        default=None, metadata={"long_names": ["--encoding"], "short_names": ["-E"]}
    )
    """Specify the text encoding of files to search."""
    no_encoding: bool = field(default=False, metadata={"long_names": ["--no-encoding"]})
    """Disable a previous `--encoding`."""
    engine: RgEngine | None = field(default=None, metadata={"long_names": ["--engine"]})
    """Specify which regex engine to use."""
    fixed_strings: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--fixed-strings"],
            "short_names": ["-F"],
            "off_names": ["--no-fixed-strings"],
        },
    )
    """Treat all patterns as literals."""
    ignore_case: bool = field(
        default=False, metadata={"long_names": ["--ignore-case"], "short_names": ["-i"]}
    )
    """Case insensitive search."""
    invert_match: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--invert-match"],
            "short_names": ["-v"],
            "off_names": ["--no-invert-match"],
        },
    )
    """Invert matching."""
    line_regexp: bool = field(
        default=False, metadata={"long_names": ["--line-regexp"], "short_names": ["-x"]}
    )
    """Show matches surrounded by line boundaries."""
    max_count: int | None = field(
        default=None, metadata={"long_names": ["--max-count"], "short_names": ["-m"]}
    )
    """Limit the number of matching lines per file."""
    mmap: bool | None = field(
        default=None, metadata={"long_names": ["--mmap"], "off_names": ["--no-mmap"]}
    )
    """Search with memory maps when possible."""
    multiline: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--multiline"],
            "short_names": ["-U"],
            "off_names": ["--no-multiline"],
        },
    )
    """Enable searching across multiple lines."""
    multiline_dotall: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--multiline-dotall"],
            "off_names": ["--no-multiline-dotall"],
        },
    )
    """Make `.` match line terminators."""
    unicode: bool | None = field(
        default=None,
        metadata={"long_names": ["--unicode"], "off_names": ["--no-unicode"]},
    )
    """Disable Unicode mode when turned off."""
    null_data: bool = field(default=False, metadata={"long_names": ["--null-data"]})
    """Use NUL as a line terminator."""
    pcre2: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--pcre2"],
            "short_names": ["-P"],
            "off_names": ["--no-pcre2"],
        },
    )
    """Enable PCRE2 matching."""
    regex_size_limit: str | None = field(
        default=None, metadata={"long_names": ["--regex-size-limit"]}
    )
    """The size limit of the compiled regex, as a number with an optional `K`, `M` or `G` suffix."""
    smart_case: bool = field(
        default=False, metadata={"long_names": ["--smart-case"], "short_names": ["-S"]}
    )
    """Search case insensitively if the pattern is all lowercase, and case sensitively otherwise."""
    stop_on_nonmatch: bool = field(
        default=False, metadata={"long_names": ["--stop-on-nonmatch"]}
    )
    """Stop searching a file after a non-matching line that follows a match."""
    text: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--text"],
            "short_names": ["-a"],
            "off_names": ["--no-text"],
        },
    )
    """Search binary files as if they were text."""
    threads: int | None = field(
        default=None, metadata={"long_names": ["--threads"], "short_names": ["-j"]}
    )
    """Set the approximate number of threads to use."""
    word_regexp: bool = field(
        default=False, metadata={"long_names": ["--word-regexp"], "short_names": ["-w"]}
    )
    """Show matches surrounded by word boundaries."""
    auto_hybrid_regex: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--auto-hybrid-regex"],
            "off_names": ["--no-auto-hybrid-regex"],
        },
    )
    """Deprecated. Use PCRE2 if appropriate."""
    pcre2_unicode: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--pcre2-unicode"],
            "off_names": ["--no-pcre2-unicode"],
        },
    )
    """Deprecated. Disable Unicode mode for PCRE2 when turned off."""
    binary: bool | None = field(
        default=None,
        metadata={"long_names": ["--binary"], "off_names": ["--no-binary"]},
    )
    """Search binary files."""
    follow: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--follow"],
            "short_names": ["-L"],
            "off_names": ["--no-follow"],
        },
    )
    """Follow symbolic links."""
    glob: list[str] = field(metadata={"long_names": ["--glob"], "short_names": ["-g"]})
    """Include or exclude file paths that match this glob."""
    glob_case_insensitive: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--glob-case-insensitive"],
            "off_names": ["--no-glob-case-insensitive"],
        },
    )
    """Process all glob patterns case insensitively."""
    hidden: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--hidden"],
            "short_names": ["-."],
            "off_names": ["--no-hidden"],
        },
    )
    """Search hidden files and directories."""
    iglob: list[str] = field(metadata={"long_names": ["--iglob"]})
    """Include or exclude file paths that match this glob, case insensitively."""
    ignore_file: list[Path] = field(metadata={"long_names": ["--ignore-file"]})
    """Specify additional ignore files."""
    ignore_file_case_insensitive: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-file-case-insensitive"],
            "off_names": ["--no-ignore-file-case-insensitive"],
        },
    )
    """Process ignore files case insensitively."""
    max_depth: int | None = field(
        default=None, metadata={"long_names": ["--max-depth"], "short_names": ["-d"]}
    )
    """Descend at most this many directories."""
    max_filesize: str | None = field(
        default=None, metadata={"long_names": ["--max-filesize"]}
    )
    """Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix."""
    ignore: bool | None = field(
        default=None,
        metadata={"long_names": ["--ignore"], "off_names": ["--no-ignore"]},
    )
    """Do not use ignore files when turned off."""
    ignore_dot: bool | None = field(
        default=None,
        metadata={"long_names": ["--ignore-dot"], "off_names": ["--no-ignore-dot"]},
    )
    """Do not use `.ignore` or `.rgignore` files when turned off."""
    ignore_exclude: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-exclude"],
            "off_names": ["--no-ignore-exclude"],
        },
    )
    """Do not use local exclusion files when turned off."""
    ignore_files: bool | None = field(
        default=None,
        metadata={"long_names": ["--ignore-files"], "off_names": ["--no-ignore-files"]},
    )
    """Do not use `--ignore-file` arguments when turned off."""
    ignore_global: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-global"],
            "off_names": ["--no-ignore-global"],
        },
    )
    """Do not use global ignore files when turned off."""
    ignore_parent: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-parent"],
            "off_names": ["--no-ignore-parent"],
        },
    )
    """Do not use ignore files in parent directories when turned off."""
    ignore_vcs: bool | None = field(
        default=None,
        metadata={"long_names": ["--ignore-vcs"], "off_names": ["--no-ignore-vcs"]},
    )
    """Do not use ignore files from source control when turned off."""
    require_git: bool | None = field(
        default=None,
        metadata={"long_names": ["--require-git"], "off_names": ["--no-require-git"]},
    )
    """Use `.gitignore` outside of git repositories when turned off."""
    one_file_system: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--one-file-system"],
            "off_names": ["--no-one-file-system"],
        },
    )
    """Skip directories on other file systems."""
    file_type: list[str] = field(
        metadata={"long_names": ["--type"], "short_names": ["-t"]}
    )
    """Only search files matching this type."""
    file_type_not: list[str] = field(
        metadata={"long_names": ["--type-not"], "short_names": ["-T"]}
    )
    """Do not search files matching this type."""
    type_add: list[str] = field(metadata={"long_names": ["--type-add"]})
    """Add a new glob for a file type."""
    type_clear: list[str] = field(metadata={"long_names": ["--type-clear"]})
    """Clear globs for a file type."""
    unrestricted: bool = field(
        default=False,
        metadata={"long_names": ["--unrestricted"], "short_names": ["-u"]},
    )
    """Reduce the level of smart filtering. May be given up to three times."""
    after_context: int | None = field(
        default=None,
        metadata={"long_names": ["--after-context"], "short_names": ["-A"]},
    )
    """Show this many lines after each match."""
    before_context: int | None = field(
        default=None,
        metadata={"long_names": ["--before-context"], "short_names": ["-B"]},
    )
    """Show this many lines before each match."""
    block_buffered: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--block-buffered"],
            "off_names": ["--no-block-buffered"],
        },
    )
    """Force block buffering."""
    byte_offset: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--byte-offset"],
            "short_names": ["-b"],
            "off_names": ["--no-byte-offset"],
        },
    )
    """Print the byte offset for each matching line."""
    color: RgColor | None = field(default=None, metadata={"long_names": ["--color"]})
    """When to use color."""
    colors: list[str] = field(metadata={"long_names": ["--colors"]})
    """Configure color settings and styles."""
    column: bool | None = field(
        default=None,
        metadata={"long_names": ["--column"], "off_names": ["--no-column"]},
    )
    """Show column numbers."""
    context: int | None = field(
        default=None, metadata={"long_names": ["--context"], "short_names": ["-C"]}
    )
    """Show this many lines before and after each match."""
    context_separator: str | None = field(
        default=None, metadata={"long_names": ["--context-separator"]}
    )
    """Set the separator for contextual chunks."""
    no_context_separator: bool = field(
        default=False, metadata={"long_names": ["--no-context-separator"]}
    )
    """Do not print a separator for contextual chunks."""
    field_context_separator: str | None = field(
        default=None, metadata={"long_names": ["--field-context-separator"]}
    )
    """Set the field context separator."""
    field_match_separator: str | None = field(
        default=None, metadata={"long_names": ["--field-match-separator"]}
    )
    """Set the field match separator."""
    heading: bool | None = field(
        default=None,
        metadata={"long_names": ["--heading"], "off_names": ["--no-heading"]},
    )
    """Print matches grouped by each file."""
    help: bool = field(
        default=False, metadata={"long_names": ["--help"], "short_names": ["-h"]}
    )
    """Show help output."""
    hostname_bin: str | None = field(
        default=None, metadata={"long_names": ["--hostname-bin"]}
    )
    """Run this program to get this system's hostname."""
    hyperlink_format: str | None = field(
        default=None, metadata={"long_names": ["--hyperlink-format"]}
    )
    """Set the format of hyperlinks."""
    include_zero: bool | None = field(
        default=None,
        metadata={"long_names": ["--include-zero"], "off_names": ["--no-include-zero"]},
    )
    """Include zero matches in summary output."""
    line_buffered: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--line-buffered"],
            "off_names": ["--no-line-buffered"],
        },
    )
    """Force line buffering."""
    line_number: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--line-number"],
            "short_names": ["-n"],
            "off_names": ["-N", "--no-line-number"],
        },
    )
    """Show line numbers, or suppress them when turned off."""
    max_columns: int | None = field(
        default=None, metadata={"long_names": ["--max-columns"], "short_names": ["-M"]}
    )
    """Omit lines longer than this many bytes."""
    max_columns_preview: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--max-columns-preview"],
            "off_names": ["--no-max-columns-preview"],
        },
    )
    """Show a preview for lines exceeding the `--max-columns` limit."""
    null: bool = field(
        default=False, metadata={"long_names": ["--null"], "short_names": ["-0"]}
    )
    """Print a NUL byte after file paths."""
    only_matching: bool = field(
        default=False,
        metadata={"long_names": ["--only-matching"], "short_names": ["-o"]},
    )
    """Print only matched parts of a line."""
    path_separator: str | None = field(
        default=None, metadata={"long_names": ["--path-separator"]}
    )
    """Set the path separator for printing paths."""
    passthru: bool = field(default=False, metadata={"long_names": ["--passthru"]})
    """Print both matching and non-matching lines."""
    pretty: bool = field(
        default=False, metadata={"long_names": ["--pretty"], "short_names": ["-p"]}
    )
    """Alias for `--color=always --heading --line-number`."""
    quiet: bool = field(
        default=False, metadata={"long_names": ["--quiet"], "short_names": ["-q"]}
    )
    """Do not print anything to stdout."""
    replace: str | None = field(
        default=None, metadata={"long_names": ["--replace"], "short_names": ["-r"]}
    )
    """Replace matches with this text."""
    sort: RgSort | None = field(default=None, metadata={"long_names": ["--sort"]})
    """Sort results in ascending order."""
    sortr: RgSort | None = field(default=None, metadata={"long_names": ["--sortr"]})
    """Sort results in descending order."""
    trim: bool | None = field(
        default=None, metadata={"long_names": ["--trim"], "off_names": ["--no-trim"]}
    )
    """Trim prefix whitespace from matches."""
    vimgrep: bool = field(default=False, metadata={"long_names": ["--vimgrep"]})
    """Print results in a vim compatible format."""
    with_filename: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--with-filename"],
            "short_names": ["-H"],
            "off_names": ["-I", "--no-filename"],
        },
    )
    """Print the file path with each matching line, or never print it when turned off."""
    sort_files: bool | None = field(
        default=None,
        metadata={"long_names": ["--sort-files"], "off_names": ["--no-sort-files"]},
    )
    """Deprecated. Sort results by file path."""
    count: bool = field(
        default=False, metadata={"long_names": ["--count"], "short_names": ["-c"]}
    )
    """Show the count of matching lines for each file."""
    count_matches: bool = field(
        default=False, metadata={"long_names": ["--count-matches"]}
    )
    """Show the count of every match for each file."""
    files_with_matches: bool = field(
        default=False,
        metadata={"long_names": ["--files-with-matches"], "short_names": ["-l"]},
    )
    """Print the paths with at least one match."""
    files_without_match: bool = field(
        default=False, metadata={"long_names": ["--files-without-match"]}
    )
    """Print the paths that contain zero matches."""
    json: bool | None = field(
        default=None, metadata={"long_names": ["--json"], "off_names": ["--no-json"]}
    )
    """Show search results in a JSON Lines format."""
    debug: bool = field(default=False, metadata={"long_names": ["--debug"]})
    """Show debug messages."""
    ignore_messages: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--ignore-messages"],
            "off_names": ["--no-ignore-messages"],
        },
    )
    """Suppress gitignore parse error messages when turned off."""
    messages: bool | None = field(
        default=None,
        metadata={"long_names": ["--messages"], "off_names": ["--no-messages"]},
    )
    """Suppress some error messages when turned off."""
    stats: bool | None = field(
        default=None, metadata={"long_names": ["--stats"], "off_names": ["--no-stats"]}
    )
    """Print statistics about the search."""
    trace: bool = field(default=False, metadata={"long_names": ["--trace"]})
    """Show trace messages."""
    files: bool = field(default=False, metadata={"long_names": ["--files"]})
    """Print each file that would be searched, without searching."""
    generate: RgGenerate | None = field(
        default=None, metadata={"long_names": ["--generate"]}
    )
    """Generate a man page or a completion script and exit."""
    no_config: bool = field(default=False, metadata={"long_names": ["--no-config"]})
    """Never read configuration files."""
    pcre2_version: bool = field(
        default=False, metadata={"long_names": ["--pcre2-version"]}
    )
    """Print the version of PCRE2 that ripgrep uses."""
    type_list: bool = field(default=False, metadata={"long_names": ["--type-list"]})
    """Show all supported file types."""
    version: bool = field(
        default=False, metadata={"long_names": ["--version"], "short_names": ["-V"]}
    )
    """Print ripgrep's version."""
    pattern: str | None = field(
        default=None,
        metadata={
            "unless": [
                "regexp",
                "file",
                "files",
                "type_list",
                "generate",
                "pcre2_version",
                "help",
                "version",
            ]
        },
    )
    """The regular expression to search for. Absent when `-e`, `-f`, `--files`, `--type-list`, `--generate`, `--pcre2-version`, `-h` or `-V` is given."""
    paths: list[Path]
    """The files or directories to search. The current directory is searched when there are none."""

    @staticmethod
    def access() -> dict[RgField, Access]:
        return {
            RgField.FILE: Access.READ,
            RgField.IGNORE_FILE: Access.READ,
            RgField.PATHS: Access.READ,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "rg", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        for path in self.file:
            sandbox.check(path, Access.READ)
        for path in self.ignore_file:
            sandbox.check(path, Access.READ)
        for path in self.paths:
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
            ["rg", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
