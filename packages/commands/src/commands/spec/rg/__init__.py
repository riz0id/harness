# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox.spec import Access

from .. import parse_arguments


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
    NO_SEARCH_ZIP = "no_search_zip"
    """Disable `--search-zip`."""
    CASE_SENSITIVE = "case_sensitive"
    """Search case sensitively."""
    CRLF = "crlf"
    """Use CRLF line terminators."""
    NO_CRLF = "no_crlf"
    """Disable `--crlf`."""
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
    NO_FIXED_STRINGS = "no_fixed_strings"
    """Disable `--fixed-strings`."""
    IGNORE_CASE = "ignore_case"
    """Case insensitive search."""
    INVERT_MATCH = "invert_match"
    """Invert matching."""
    NO_INVERT_MATCH = "no_invert_match"
    """Disable `--invert-match`."""
    LINE_REGEXP = "line_regexp"
    """Show matches surrounded by line boundaries."""
    MAX_COUNT = "max_count"
    """Limit the number of matching lines per file."""
    MMAP = "mmap"
    """Search with memory maps when possible."""
    NO_MMAP = "no_mmap"
    """Disable `--mmap`."""
    MULTILINE = "multiline"
    """Enable searching across multiple lines."""
    NO_MULTILINE = "no_multiline"
    """Disable `--multiline`."""
    MULTILINE_DOTALL = "multiline_dotall"
    """Make `.` match line terminators."""
    NO_MULTILINE_DOTALL = "no_multiline_dotall"
    """Disable `--multiline-dotall`."""
    NO_UNICODE = "no_unicode"
    """Disable Unicode mode."""
    UNICODE = "unicode"
    """Disable `--no-unicode`."""
    NULL_DATA = "null_data"
    """Use NUL as a line terminator."""
    PCRE2 = "pcre2"
    """Enable PCRE2 matching."""
    NO_PCRE2 = "no_pcre2"
    """Disable `--pcre2`."""
    REGEX_SIZE_LIMIT = "regex_size_limit"
    """The size limit of the compiled regex, as a number with an optional `K`, `M` or `G` suffix."""
    SMART_CASE = "smart_case"
    """Search case insensitively if the pattern is all lowercase, and case sensitively otherwise."""
    STOP_ON_NONMATCH = "stop_on_nonmatch"
    """Stop searching a file after a non-matching line that follows a match."""
    TEXT = "text"
    """Search binary files as if they were text."""
    NO_TEXT = "no_text"
    """Disable `--text`."""
    THREADS = "threads"
    """Set the approximate number of threads to use."""
    WORD_REGEXP = "word_regexp"
    """Show matches surrounded by word boundaries."""
    AUTO_HYBRID_REGEX = "auto_hybrid_regex"
    """Deprecated. Use PCRE2 if appropriate."""
    NO_AUTO_HYBRID_REGEX = "no_auto_hybrid_regex"
    """Disable `--auto-hybrid-regex`."""
    NO_PCRE2_UNICODE = "no_pcre2_unicode"
    """Deprecated. Disable Unicode mode for PCRE2."""
    PCRE2_UNICODE = "pcre2_unicode"
    """Disable `--no-pcre2-unicode`."""
    BINARY = "binary"
    """Search binary files."""
    NO_BINARY = "no_binary"
    """Disable `--binary`."""
    FOLLOW = "follow"
    """Follow symbolic links."""
    NO_FOLLOW = "no_follow"
    """Disable `--follow`."""
    GLOB = "glob"
    """Include or exclude file paths that match this glob."""
    GLOB_CASE_INSENSITIVE = "glob_case_insensitive"
    """Process all glob patterns case insensitively."""
    NO_GLOB_CASE_INSENSITIVE = "no_glob_case_insensitive"
    """Disable `--glob-case-insensitive`."""
    HIDDEN = "hidden"
    """Search hidden files and directories."""
    NO_HIDDEN = "no_hidden"
    """Disable `--hidden`."""
    IGLOB = "iglob"
    """Include or exclude file paths that match this glob, case insensitively."""
    IGNORE_FILE = "ignore_file"
    """Specify additional ignore files."""
    IGNORE_FILE_CASE_INSENSITIVE = "ignore_file_case_insensitive"
    """Process ignore files case insensitively."""
    NO_IGNORE_FILE_CASE_INSENSITIVE = "no_ignore_file_case_insensitive"
    """Disable `--ignore-file-case-insensitive`."""
    MAX_DEPTH = "max_depth"
    """Descend at most this many directories."""
    MAX_FILESIZE = "max_filesize"
    """Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix."""
    NO_IGNORE = "no_ignore"
    """Do not use ignore files."""
    IGNORE = "ignore"
    """Disable `--no-ignore`."""
    NO_IGNORE_DOT = "no_ignore_dot"
    """Do not use `.ignore` or `.rgignore` files."""
    IGNORE_DOT = "ignore_dot"
    """Disable `--no-ignore-dot`."""
    NO_IGNORE_EXCLUDE = "no_ignore_exclude"
    """Do not use local exclusion files."""
    IGNORE_EXCLUDE = "ignore_exclude"
    """Disable `--no-ignore-exclude`."""
    NO_IGNORE_FILES = "no_ignore_files"
    """Do not use `--ignore-file` arguments."""
    IGNORE_FILES = "ignore_files"
    """Disable `--no-ignore-files`."""
    NO_IGNORE_GLOBAL = "no_ignore_global"
    """Do not use global ignore files."""
    IGNORE_GLOBAL = "ignore_global"
    """Disable `--no-ignore-global`."""
    NO_IGNORE_PARENT = "no_ignore_parent"
    """Do not use ignore files in parent directories."""
    IGNORE_PARENT = "ignore_parent"
    """Disable `--no-ignore-parent`."""
    NO_IGNORE_VCS = "no_ignore_vcs"
    """Do not use ignore files from source control."""
    IGNORE_VCS = "ignore_vcs"
    """Disable `--no-ignore-vcs`."""
    NO_REQUIRE_GIT = "no_require_git"
    """Use `.gitignore` outside of git repositories."""
    REQUIRE_GIT = "require_git"
    """Disable `--no-require-git`."""
    ONE_FILE_SYSTEM = "one_file_system"
    """Skip directories on other file systems."""
    NO_ONE_FILE_SYSTEM = "no_one_file_system"
    """Disable `--one-file-system`."""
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
    NO_BLOCK_BUFFERED = "no_block_buffered"
    """Disable `--block-buffered`."""
    BYTE_OFFSET = "byte_offset"
    """Print the byte offset for each matching line."""
    NO_BYTE_OFFSET = "no_byte_offset"
    """Disable `--byte-offset`."""
    COLOR = "color"
    """When to use color."""
    COLORS = "colors"
    """Configure color settings and styles."""
    COLUMN = "column"
    """Show column numbers."""
    NO_COLUMN = "no_column"
    """Disable `--column`."""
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
    NO_HEADING = "no_heading"
    """Disable `--heading`."""
    HELP = "help"
    """Show help output."""
    HOSTNAME_BIN = "hostname_bin"
    """Run this program to get this system's hostname."""
    HYPERLINK_FORMAT = "hyperlink_format"
    """Set the format of hyperlinks."""
    INCLUDE_ZERO = "include_zero"
    """Include zero matches in summary output."""
    NO_INCLUDE_ZERO = "no_include_zero"
    """Disable `--include-zero`."""
    LINE_BUFFERED = "line_buffered"
    """Force line buffering."""
    NO_LINE_BUFFERED = "no_line_buffered"
    """Disable `--line-buffered`."""
    LINE_NUMBER = "line_number"
    """Show line numbers."""
    NO_LINE_NUMBER = "no_line_number"
    """Suppress line numbers."""
    MAX_COLUMNS = "max_columns"
    """Omit lines longer than this many bytes."""
    MAX_COLUMNS_PREVIEW = "max_columns_preview"
    """Show a preview for lines exceeding the `--max-columns` limit."""
    NO_MAX_COLUMNS_PREVIEW = "no_max_columns_preview"
    """Disable `--max-columns-preview`."""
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
    NO_TRIM = "no_trim"
    """Disable `--trim`."""
    VIMGREP = "vimgrep"
    """Print results in a vim compatible format."""
    WITH_FILENAME = "with_filename"
    """Print the file path with each matching line."""
    NO_FILENAME = "no_filename"
    """Never print the path with each matching line."""
    SORT_FILES = "sort_files"
    """Deprecated. Sort results by file path."""
    NO_SORT_FILES = "no_sort_files"
    """Disable `--sort-files`."""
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
    NO_JSON = "no_json"
    """Disable `--json`."""
    DEBUG = "debug"
    """Show debug messages."""
    NO_IGNORE_MESSAGES = "no_ignore_messages"
    """Suppress gitignore parse error messages."""
    IGNORE_MESSAGES = "ignore_messages"
    """Disable `--no-ignore-messages`."""
    NO_MESSAGES = "no_messages"
    """Suppress some error messages."""
    MESSAGES = "messages"
    """Disable `--no-messages`."""
    STATS = "stats"
    """Print statistics about the search."""
    NO_STATS = "no_stats"
    """Disable `--stats`."""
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
    search_zip: bool = field(
        default=False, metadata={"long_names": ["--search-zip"], "short_names": ["-z"]}
    )
    """Search in compressed files."""
    no_search_zip: bool = field(
        default=False, metadata={"long_names": ["--no-search-zip"]}
    )
    """Disable `--search-zip`."""
    case_sensitive: bool = field(
        default=False,
        metadata={"long_names": ["--case-sensitive"], "short_names": ["-s"]},
    )
    """Search case sensitively."""
    crlf: bool = field(default=False, metadata={"long_names": ["--crlf"]})
    """Use CRLF line terminators."""
    no_crlf: bool = field(default=False, metadata={"long_names": ["--no-crlf"]})
    """Disable `--crlf`."""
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
    fixed_strings: bool = field(
        default=False,
        metadata={"long_names": ["--fixed-strings"], "short_names": ["-F"]},
    )
    """Treat all patterns as literals."""
    no_fixed_strings: bool = field(
        default=False, metadata={"long_names": ["--no-fixed-strings"]}
    )
    """Disable `--fixed-strings`."""
    ignore_case: bool = field(
        default=False, metadata={"long_names": ["--ignore-case"], "short_names": ["-i"]}
    )
    """Case insensitive search."""
    invert_match: bool = field(
        default=False,
        metadata={"long_names": ["--invert-match"], "short_names": ["-v"]},
    )
    """Invert matching."""
    no_invert_match: bool = field(
        default=False, metadata={"long_names": ["--no-invert-match"]}
    )
    """Disable `--invert-match`."""
    line_regexp: bool = field(
        default=False, metadata={"long_names": ["--line-regexp"], "short_names": ["-x"]}
    )
    """Show matches surrounded by line boundaries."""
    max_count: int | None = field(
        default=None, metadata={"long_names": ["--max-count"], "short_names": ["-m"]}
    )
    """Limit the number of matching lines per file."""
    mmap: bool = field(default=False, metadata={"long_names": ["--mmap"]})
    """Search with memory maps when possible."""
    no_mmap: bool = field(default=False, metadata={"long_names": ["--no-mmap"]})
    """Disable `--mmap`."""
    multiline: bool = field(
        default=False, metadata={"long_names": ["--multiline"], "short_names": ["-U"]}
    )
    """Enable searching across multiple lines."""
    no_multiline: bool = field(
        default=False, metadata={"long_names": ["--no-multiline"]}
    )
    """Disable `--multiline`."""
    multiline_dotall: bool = field(
        default=False, metadata={"long_names": ["--multiline-dotall"]}
    )
    """Make `.` match line terminators."""
    no_multiline_dotall: bool = field(
        default=False, metadata={"long_names": ["--no-multiline-dotall"]}
    )
    """Disable `--multiline-dotall`."""
    no_unicode: bool = field(default=False, metadata={"long_names": ["--no-unicode"]})
    """Disable Unicode mode."""
    unicode: bool = field(default=False, metadata={"long_names": ["--unicode"]})
    """Disable `--no-unicode`."""
    null_data: bool = field(default=False, metadata={"long_names": ["--null-data"]})
    """Use NUL as a line terminator."""
    pcre2: bool = field(
        default=False, metadata={"long_names": ["--pcre2"], "short_names": ["-P"]}
    )
    """Enable PCRE2 matching."""
    no_pcre2: bool = field(default=False, metadata={"long_names": ["--no-pcre2"]})
    """Disable `--pcre2`."""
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
    text: bool = field(
        default=False, metadata={"long_names": ["--text"], "short_names": ["-a"]}
    )
    """Search binary files as if they were text."""
    no_text: bool = field(default=False, metadata={"long_names": ["--no-text"]})
    """Disable `--text`."""
    threads: int | None = field(
        default=None, metadata={"long_names": ["--threads"], "short_names": ["-j"]}
    )
    """Set the approximate number of threads to use."""
    word_regexp: bool = field(
        default=False, metadata={"long_names": ["--word-regexp"], "short_names": ["-w"]}
    )
    """Show matches surrounded by word boundaries."""
    auto_hybrid_regex: bool = field(
        default=False, metadata={"long_names": ["--auto-hybrid-regex"]}
    )
    """Deprecated. Use PCRE2 if appropriate."""
    no_auto_hybrid_regex: bool = field(
        default=False, metadata={"long_names": ["--no-auto-hybrid-regex"]}
    )
    """Disable `--auto-hybrid-regex`."""
    no_pcre2_unicode: bool = field(
        default=False, metadata={"long_names": ["--no-pcre2-unicode"]}
    )
    """Deprecated. Disable Unicode mode for PCRE2."""
    pcre2_unicode: bool = field(
        default=False, metadata={"long_names": ["--pcre2-unicode"]}
    )
    """Disable `--no-pcre2-unicode`."""
    binary: bool = field(default=False, metadata={"long_names": ["--binary"]})
    """Search binary files."""
    no_binary: bool = field(default=False, metadata={"long_names": ["--no-binary"]})
    """Disable `--binary`."""
    follow: bool = field(
        default=False, metadata={"long_names": ["--follow"], "short_names": ["-L"]}
    )
    """Follow symbolic links."""
    no_follow: bool = field(default=False, metadata={"long_names": ["--no-follow"]})
    """Disable `--follow`."""
    glob: list[str] = field(metadata={"long_names": ["--glob"], "short_names": ["-g"]})
    """Include or exclude file paths that match this glob."""
    glob_case_insensitive: bool = field(
        default=False, metadata={"long_names": ["--glob-case-insensitive"]}
    )
    """Process all glob patterns case insensitively."""
    no_glob_case_insensitive: bool = field(
        default=False, metadata={"long_names": ["--no-glob-case-insensitive"]}
    )
    """Disable `--glob-case-insensitive`."""
    hidden: bool = field(
        default=False, metadata={"long_names": ["--hidden"], "short_names": ["-."]}
    )
    """Search hidden files and directories."""
    no_hidden: bool = field(default=False, metadata={"long_names": ["--no-hidden"]})
    """Disable `--hidden`."""
    iglob: list[str] = field(metadata={"long_names": ["--iglob"]})
    """Include or exclude file paths that match this glob, case insensitively."""
    ignore_file: list[Path] = field(metadata={"long_names": ["--ignore-file"]})
    """Specify additional ignore files."""
    ignore_file_case_insensitive: bool = field(
        default=False, metadata={"long_names": ["--ignore-file-case-insensitive"]}
    )
    """Process ignore files case insensitively."""
    no_ignore_file_case_insensitive: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-file-case-insensitive"]}
    )
    """Disable `--ignore-file-case-insensitive`."""
    max_depth: int | None = field(
        default=None, metadata={"long_names": ["--max-depth"], "short_names": ["-d"]}
    )
    """Descend at most this many directories."""
    max_filesize: str | None = field(
        default=None, metadata={"long_names": ["--max-filesize"]}
    )
    """Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix."""
    no_ignore: bool = field(default=False, metadata={"long_names": ["--no-ignore"]})
    """Do not use ignore files."""
    ignore: bool = field(default=False, metadata={"long_names": ["--ignore"]})
    """Disable `--no-ignore`."""
    no_ignore_dot: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-dot"]}
    )
    """Do not use `.ignore` or `.rgignore` files."""
    ignore_dot: bool = field(default=False, metadata={"long_names": ["--ignore-dot"]})
    """Disable `--no-ignore-dot`."""
    no_ignore_exclude: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-exclude"]}
    )
    """Do not use local exclusion files."""
    ignore_exclude: bool = field(
        default=False, metadata={"long_names": ["--ignore-exclude"]}
    )
    """Disable `--no-ignore-exclude`."""
    no_ignore_files: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-files"]}
    )
    """Do not use `--ignore-file` arguments."""
    ignore_files: bool = field(
        default=False, metadata={"long_names": ["--ignore-files"]}
    )
    """Disable `--no-ignore-files`."""
    no_ignore_global: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-global"]}
    )
    """Do not use global ignore files."""
    ignore_global: bool = field(
        default=False, metadata={"long_names": ["--ignore-global"]}
    )
    """Disable `--no-ignore-global`."""
    no_ignore_parent: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-parent"]}
    )
    """Do not use ignore files in parent directories."""
    ignore_parent: bool = field(
        default=False, metadata={"long_names": ["--ignore-parent"]}
    )
    """Disable `--no-ignore-parent`."""
    no_ignore_vcs: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-vcs"]}
    )
    """Do not use ignore files from source control."""
    ignore_vcs: bool = field(default=False, metadata={"long_names": ["--ignore-vcs"]})
    """Disable `--no-ignore-vcs`."""
    no_require_git: bool = field(
        default=False, metadata={"long_names": ["--no-require-git"]}
    )
    """Use `.gitignore` outside of git repositories."""
    require_git: bool = field(default=False, metadata={"long_names": ["--require-git"]})
    """Disable `--no-require-git`."""
    one_file_system: bool = field(
        default=False, metadata={"long_names": ["--one-file-system"]}
    )
    """Skip directories on other file systems."""
    no_one_file_system: bool = field(
        default=False, metadata={"long_names": ["--no-one-file-system"]}
    )
    """Disable `--one-file-system`."""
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
    block_buffered: bool = field(
        default=False, metadata={"long_names": ["--block-buffered"]}
    )
    """Force block buffering."""
    no_block_buffered: bool = field(
        default=False, metadata={"long_names": ["--no-block-buffered"]}
    )
    """Disable `--block-buffered`."""
    byte_offset: bool = field(
        default=False, metadata={"long_names": ["--byte-offset"], "short_names": ["-b"]}
    )
    """Print the byte offset for each matching line."""
    no_byte_offset: bool = field(
        default=False, metadata={"long_names": ["--no-byte-offset"]}
    )
    """Disable `--byte-offset`."""
    color: RgColor | None = field(default=None, metadata={"long_names": ["--color"]})
    """When to use color."""
    colors: list[str] = field(metadata={"long_names": ["--colors"]})
    """Configure color settings and styles."""
    column: bool = field(default=False, metadata={"long_names": ["--column"]})
    """Show column numbers."""
    no_column: bool = field(default=False, metadata={"long_names": ["--no-column"]})
    """Disable `--column`."""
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
    heading: bool = field(default=False, metadata={"long_names": ["--heading"]})
    """Print matches grouped by each file."""
    no_heading: bool = field(default=False, metadata={"long_names": ["--no-heading"]})
    """Disable `--heading`."""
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
    include_zero: bool = field(
        default=False, metadata={"long_names": ["--include-zero"]}
    )
    """Include zero matches in summary output."""
    no_include_zero: bool = field(
        default=False, metadata={"long_names": ["--no-include-zero"]}
    )
    """Disable `--include-zero`."""
    line_buffered: bool = field(
        default=False, metadata={"long_names": ["--line-buffered"]}
    )
    """Force line buffering."""
    no_line_buffered: bool = field(
        default=False, metadata={"long_names": ["--no-line-buffered"]}
    )
    """Disable `--line-buffered`."""
    line_number: bool = field(
        default=False, metadata={"long_names": ["--line-number"], "short_names": ["-n"]}
    )
    """Show line numbers."""
    no_line_number: bool = field(
        default=False,
        metadata={"long_names": ["--no-line-number"], "short_names": ["-N"]},
    )
    """Suppress line numbers."""
    max_columns: int | None = field(
        default=None, metadata={"long_names": ["--max-columns"], "short_names": ["-M"]}
    )
    """Omit lines longer than this many bytes."""
    max_columns_preview: bool = field(
        default=False, metadata={"long_names": ["--max-columns-preview"]}
    )
    """Show a preview for lines exceeding the `--max-columns` limit."""
    no_max_columns_preview: bool = field(
        default=False, metadata={"long_names": ["--no-max-columns-preview"]}
    )
    """Disable `--max-columns-preview`."""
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
    trim: bool = field(default=False, metadata={"long_names": ["--trim"]})
    """Trim prefix whitespace from matches."""
    no_trim: bool = field(default=False, metadata={"long_names": ["--no-trim"]})
    """Disable `--trim`."""
    vimgrep: bool = field(default=False, metadata={"long_names": ["--vimgrep"]})
    """Print results in a vim compatible format."""
    with_filename: bool = field(
        default=False,
        metadata={"long_names": ["--with-filename"], "short_names": ["-H"]},
    )
    """Print the file path with each matching line."""
    no_filename: bool = field(
        default=False, metadata={"long_names": ["--no-filename"], "short_names": ["-I"]}
    )
    """Never print the path with each matching line."""
    sort_files: bool = field(default=False, metadata={"long_names": ["--sort-files"]})
    """Deprecated. Sort results by file path."""
    no_sort_files: bool = field(
        default=False, metadata={"long_names": ["--no-sort-files"]}
    )
    """Disable `--sort-files`."""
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
    json: bool = field(default=False, metadata={"long_names": ["--json"]})
    """Show search results in a JSON Lines format."""
    no_json: bool = field(default=False, metadata={"long_names": ["--no-json"]})
    """Disable `--json`."""
    debug: bool = field(default=False, metadata={"long_names": ["--debug"]})
    """Show debug messages."""
    no_ignore_messages: bool = field(
        default=False, metadata={"long_names": ["--no-ignore-messages"]}
    )
    """Suppress gitignore parse error messages."""
    ignore_messages: bool = field(
        default=False, metadata={"long_names": ["--ignore-messages"]}
    )
    """Disable `--no-ignore-messages`."""
    no_messages: bool = field(default=False, metadata={"long_names": ["--no-messages"]})
    """Suppress some error messages."""
    messages: bool = field(default=False, metadata={"long_names": ["--messages"]})
    """Disable `--no-messages`."""
    stats: bool = field(default=False, metadata={"long_names": ["--stats"]})
    """Print statistics about the search."""
    no_stats: bool = field(default=False, metadata={"long_names": ["--no-stats"]})
    """Disable `--stats`."""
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
