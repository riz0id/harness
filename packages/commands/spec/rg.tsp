import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

union RgColor {
  "never",
  "auto",
  "always",
  "ansi",
}

union RgEngine {
  "default",
  "pcre2",
  "auto",
}

union RgGenerate {
  "man",
  "complete-bash",
  "complete-zsh",
  "complete-fish",
  "complete-powershell",
}

union RgSort {
  "none",
  "path",
  "modified",
  "accessed",
  "created",
}

@doc("Recursively search the current directory for lines matching a pattern, as ripgrep's `rg` does.")
@command("rg")
model Rg {
  @doc("A pattern to search for.")
  @short_name("-e")
  @long_name("--regexp")
  regexp: string[];

  @doc("Search for patterns from this file.")
  @short_name("-f")
  @long_name("--file")
  @effect(Access.READ)
  file: Path[];

  @doc("Search the output of this command for each path.")
  @long_name("--pre")
  pre?: string;

  @doc("Disable a previous `--pre`.")
  @long_name("--no-pre")
  no_pre: boolean = false;

  @doc("Include or exclude files from a preprocessor.")
  @long_name("--pre-glob")
  pre_glob: string[];

  @doc("Search in compressed files.")
  @short_name("-z")
  @long_name("--search-zip")
  search_zip: boolean = false;

  @doc("Disable `--search-zip`.")
  @long_name("--no-search-zip")
  no_search_zip: boolean = false;

  @doc("Search case sensitively.")
  @short_name("-s")
  @long_name("--case-sensitive")
  case_sensitive: boolean = false;

  @doc("Use CRLF line terminators.")
  @long_name("--crlf")
  crlf: boolean = false;

  @doc("Disable `--crlf`.")
  @long_name("--no-crlf")
  no_crlf: boolean = false;

  @doc("The upper size limit of the regex DFA, as a number with an optional `K`, `M` or `G` suffix.")
  @long_name("--dfa-size-limit")
  dfa_size_limit?: string;

  @doc("Specify the text encoding of files to search.")
  @short_name("-E")
  @long_name("--encoding")
  encoding?: string;

  @doc("Disable a previous `--encoding`.")
  @long_name("--no-encoding")
  no_encoding: boolean = false;

  @doc("Specify which regex engine to use.")
  @long_name("--engine")
  engine?: RgEngine;

  @doc("Treat all patterns as literals.")
  @short_name("-F")
  @long_name("--fixed-strings")
  fixed_strings: boolean = false;

  @doc("Disable `--fixed-strings`.")
  @long_name("--no-fixed-strings")
  no_fixed_strings: boolean = false;

  @doc("Case insensitive search.")
  @short_name("-i")
  @long_name("--ignore-case")
  ignore_case: boolean = false;

  @doc("Invert matching.")
  @short_name("-v")
  @long_name("--invert-match")
  invert_match: boolean = false;

  @doc("Disable `--invert-match`.")
  @long_name("--no-invert-match")
  no_invert_match: boolean = false;

  @doc("Show matches surrounded by line boundaries.")
  @short_name("-x")
  @long_name("--line-regexp")
  line_regexp: boolean = false;

  @doc("Limit the number of matching lines per file.")
  @short_name("-m")
  @long_name("--max-count")
  max_count?: int32;

  @doc("Search with memory maps when possible.")
  @long_name("--mmap")
  mmap: boolean = false;

  @doc("Disable `--mmap`.")
  @long_name("--no-mmap")
  no_mmap: boolean = false;

  @doc("Enable searching across multiple lines.")
  @short_name("-U")
  @long_name("--multiline")
  multiline: boolean = false;

  @doc("Disable `--multiline`.")
  @long_name("--no-multiline")
  no_multiline: boolean = false;

  @doc("Make `.` match line terminators.")
  @long_name("--multiline-dotall")
  multiline_dotall: boolean = false;

  @doc("Disable `--multiline-dotall`.")
  @long_name("--no-multiline-dotall")
  no_multiline_dotall: boolean = false;

  @doc("Disable Unicode mode.")
  @long_name("--no-unicode")
  no_unicode: boolean = false;

  @doc("Disable `--no-unicode`.")
  @long_name("--unicode")
  unicode: boolean = false;

  @doc("Use NUL as a line terminator.")
  @long_name("--null-data")
  null_data: boolean = false;

  @doc("Enable PCRE2 matching.")
  @short_name("-P")
  @long_name("--pcre2")
  pcre2: boolean = false;

  @doc("Disable `--pcre2`.")
  @long_name("--no-pcre2")
  no_pcre2: boolean = false;

  @doc("The size limit of the compiled regex, as a number with an optional `K`, `M` or `G` suffix.")
  @long_name("--regex-size-limit")
  regex_size_limit?: string;

  @doc("Search case insensitively if the pattern is all lowercase, and case sensitively otherwise.")
  @short_name("-S")
  @long_name("--smart-case")
  smart_case: boolean = false;

  @doc("Stop searching a file after a non-matching line that follows a match.")
  @long_name("--stop-on-nonmatch")
  stop_on_nonmatch: boolean = false;

  @doc("Search binary files as if they were text.")
  @short_name("-a")
  @long_name("--text")
  text: boolean = false;

  @doc("Disable `--text`.")
  @long_name("--no-text")
  no_text: boolean = false;

  @doc("Set the approximate number of threads to use.")
  @short_name("-j")
  @long_name("--threads")
  threads?: int32;

  @doc("Show matches surrounded by word boundaries.")
  @short_name("-w")
  @long_name("--word-regexp")
  word_regexp: boolean = false;

  @doc("Deprecated. Use PCRE2 if appropriate.")
  @long_name("--auto-hybrid-regex")
  auto_hybrid_regex: boolean = false;

  @doc("Disable `--auto-hybrid-regex`.")
  @long_name("--no-auto-hybrid-regex")
  no_auto_hybrid_regex: boolean = false;

  @doc("Deprecated. Disable Unicode mode for PCRE2.")
  @long_name("--no-pcre2-unicode")
  no_pcre2_unicode: boolean = false;

  @doc("Disable `--no-pcre2-unicode`.")
  @long_name("--pcre2-unicode")
  pcre2_unicode: boolean = false;

  @doc("Search binary files.")
  @long_name("--binary")
  binary: boolean = false;

  @doc("Disable `--binary`.")
  @long_name("--no-binary")
  no_binary: boolean = false;

  @doc("Follow symbolic links.")
  @short_name("-L")
  @long_name("--follow")
  follow: boolean = false;

  @doc("Disable `--follow`.")
  @long_name("--no-follow")
  no_follow: boolean = false;

  @doc("Include or exclude file paths that match this glob.")
  @short_name("-g")
  @long_name("--glob")
  glob: string[];

  @doc("Process all glob patterns case insensitively.")
  @long_name("--glob-case-insensitive")
  glob_case_insensitive: boolean = false;

  @doc("Disable `--glob-case-insensitive`.")
  @long_name("--no-glob-case-insensitive")
  no_glob_case_insensitive: boolean = false;

  @doc("Search hidden files and directories.")
  @short_name("-.")
  @long_name("--hidden")
  hidden: boolean = false;

  @doc("Disable `--hidden`.")
  @long_name("--no-hidden")
  no_hidden: boolean = false;

  @doc("Include or exclude file paths that match this glob, case insensitively.")
  @long_name("--iglob")
  iglob: string[];

  @doc("Specify additional ignore files.")
  @long_name("--ignore-file")
  @effect(Access.READ)
  ignore_file: Path[];

  @doc("Process ignore files case insensitively.")
  @long_name("--ignore-file-case-insensitive")
  ignore_file_case_insensitive: boolean = false;

  @doc("Disable `--ignore-file-case-insensitive`.")
  @long_name("--no-ignore-file-case-insensitive")
  no_ignore_file_case_insensitive: boolean = false;

  @doc("Descend at most this many directories.")
  @short_name("-d")
  @long_name("--max-depth")
  max_depth?: int32;

  @doc("Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix.")
  @long_name("--max-filesize")
  max_filesize?: string;

  @doc("Do not use ignore files.")
  @long_name("--no-ignore")
  no_ignore: boolean = false;

  @doc("Disable `--no-ignore`.")
  @long_name("--ignore")
  ignore: boolean = false;

  @doc("Do not use `.ignore` or `.rgignore` files.")
  @long_name("--no-ignore-dot")
  no_ignore_dot: boolean = false;

  @doc("Disable `--no-ignore-dot`.")
  @long_name("--ignore-dot")
  ignore_dot: boolean = false;

  @doc("Do not use local exclusion files.")
  @long_name("--no-ignore-exclude")
  no_ignore_exclude: boolean = false;

  @doc("Disable `--no-ignore-exclude`.")
  @long_name("--ignore-exclude")
  ignore_exclude: boolean = false;

  @doc("Do not use `--ignore-file` arguments.")
  @long_name("--no-ignore-files")
  no_ignore_files: boolean = false;

  @doc("Disable `--no-ignore-files`.")
  @long_name("--ignore-files")
  ignore_files: boolean = false;

  @doc("Do not use global ignore files.")
  @long_name("--no-ignore-global")
  no_ignore_global: boolean = false;

  @doc("Disable `--no-ignore-global`.")
  @long_name("--ignore-global")
  ignore_global: boolean = false;

  @doc("Do not use ignore files in parent directories.")
  @long_name("--no-ignore-parent")
  no_ignore_parent: boolean = false;

  @doc("Disable `--no-ignore-parent`.")
  @long_name("--ignore-parent")
  ignore_parent: boolean = false;

  @doc("Do not use ignore files from source control.")
  @long_name("--no-ignore-vcs")
  no_ignore_vcs: boolean = false;

  @doc("Disable `--no-ignore-vcs`.")
  @long_name("--ignore-vcs")
  ignore_vcs: boolean = false;

  @doc("Use `.gitignore` outside of git repositories.")
  @long_name("--no-require-git")
  no_require_git: boolean = false;

  @doc("Disable `--no-require-git`.")
  @long_name("--require-git")
  require_git: boolean = false;

  @doc("Skip directories on other file systems.")
  @long_name("--one-file-system")
  one_file_system: boolean = false;

  @doc("Disable `--one-file-system`.")
  @long_name("--no-one-file-system")
  no_one_file_system: boolean = false;

  @doc("Only search files matching this type.")
  @short_name("-t")
  @long_name("--type")
  file_type: string[];

  @doc("Do not search files matching this type.")
  @short_name("-T")
  @long_name("--type-not")
  file_type_not: string[];

  @doc("Add a new glob for a file type.")
  @long_name("--type-add")
  type_add: string[];

  @doc("Clear globs for a file type.")
  @long_name("--type-clear")
  type_clear: string[];

  @doc("Reduce the level of smart filtering. May be given up to three times.")
  @short_name("-u")
  @long_name("--unrestricted")
  unrestricted: boolean = false;

  @doc("Show this many lines after each match.")
  @short_name("-A")
  @long_name("--after-context")
  after_context?: int32;

  @doc("Show this many lines before each match.")
  @short_name("-B")
  @long_name("--before-context")
  before_context?: int32;

  @doc("Force block buffering.")
  @long_name("--block-buffered")
  block_buffered: boolean = false;

  @doc("Disable `--block-buffered`.")
  @long_name("--no-block-buffered")
  no_block_buffered: boolean = false;

  @doc("Print the byte offset for each matching line.")
  @short_name("-b")
  @long_name("--byte-offset")
  byte_offset: boolean = false;

  @doc("Disable `--byte-offset`.")
  @long_name("--no-byte-offset")
  no_byte_offset: boolean = false;

  @doc("When to use color.")
  @long_name("--color")
  color?: RgColor;

  @doc("Configure color settings and styles.")
  @long_name("--colors")
  colors: string[];

  @doc("Show column numbers.")
  @long_name("--column")
  column: boolean = false;

  @doc("Disable `--column`.")
  @long_name("--no-column")
  no_column: boolean = false;

  @doc("Show this many lines before and after each match.")
  @short_name("-C")
  @long_name("--context")
  context?: int32;

  @doc("Set the separator for contextual chunks.")
  @long_name("--context-separator")
  context_separator?: string;

  @doc("Do not print a separator for contextual chunks.")
  @long_name("--no-context-separator")
  no_context_separator: boolean = false;

  @doc("Set the field context separator.")
  @long_name("--field-context-separator")
  field_context_separator?: string;

  @doc("Set the field match separator.")
  @long_name("--field-match-separator")
  field_match_separator?: string;

  @doc("Print matches grouped by each file.")
  @long_name("--heading")
  heading: boolean = false;

  @doc("Disable `--heading`.")
  @long_name("--no-heading")
  no_heading: boolean = false;

  @doc("Show help output.")
  @short_name("-h")
  @long_name("--help")
  help: boolean = false;

  @doc("Run this program to get this system's hostname.")
  @long_name("--hostname-bin")
  hostname_bin?: string;

  @doc("Set the format of hyperlinks.")
  @long_name("--hyperlink-format")
  hyperlink_format?: string;

  @doc("Include zero matches in summary output.")
  @long_name("--include-zero")
  include_zero: boolean = false;

  @doc("Disable `--include-zero`.")
  @long_name("--no-include-zero")
  no_include_zero: boolean = false;

  @doc("Force line buffering.")
  @long_name("--line-buffered")
  line_buffered: boolean = false;

  @doc("Disable `--line-buffered`.")
  @long_name("--no-line-buffered")
  no_line_buffered: boolean = false;

  @doc("Show line numbers.")
  @short_name("-n")
  @long_name("--line-number")
  line_number: boolean = false;

  @doc("Suppress line numbers.")
  @short_name("-N")
  @long_name("--no-line-number")
  no_line_number: boolean = false;

  @doc("Omit lines longer than this many bytes.")
  @short_name("-M")
  @long_name("--max-columns")
  max_columns?: int32;

  @doc("Show a preview for lines exceeding the `--max-columns` limit.")
  @long_name("--max-columns-preview")
  max_columns_preview: boolean = false;

  @doc("Disable `--max-columns-preview`.")
  @long_name("--no-max-columns-preview")
  no_max_columns_preview: boolean = false;

  @doc("Print a NUL byte after file paths.")
  @short_name("-0")
  @long_name("--null")
  null: boolean = false;

  @doc("Print only matched parts of a line.")
  @short_name("-o")
  @long_name("--only-matching")
  only_matching: boolean = false;

  @doc("Set the path separator for printing paths.")
  @long_name("--path-separator")
  path_separator?: string;

  @doc("Print both matching and non-matching lines.")
  @long_name("--passthru")
  passthru: boolean = false;

  @doc("Alias for `--color=always --heading --line-number`.")
  @short_name("-p")
  @long_name("--pretty")
  pretty: boolean = false;

  @doc("Do not print anything to stdout.")
  @short_name("-q")
  @long_name("--quiet")
  quiet: boolean = false;

  @doc("Replace matches with this text.")
  @short_name("-r")
  @long_name("--replace")
  replace?: string;

  @doc("Sort results in ascending order.")
  @long_name("--sort")
  sort?: RgSort;

  @doc("Sort results in descending order.")
  @long_name("--sortr")
  sortr?: RgSort;

  @doc("Trim prefix whitespace from matches.")
  @long_name("--trim")
  trim: boolean = false;

  @doc("Disable `--trim`.")
  @long_name("--no-trim")
  no_trim: boolean = false;

  @doc("Print results in a vim compatible format.")
  @long_name("--vimgrep")
  vimgrep: boolean = false;

  @doc("Print the file path with each matching line.")
  @short_name("-H")
  @long_name("--with-filename")
  with_filename: boolean = false;

  @doc("Never print the path with each matching line.")
  @short_name("-I")
  @long_name("--no-filename")
  no_filename: boolean = false;

  @doc("Deprecated. Sort results by file path.")
  @long_name("--sort-files")
  sort_files: boolean = false;

  @doc("Disable `--sort-files`.")
  @long_name("--no-sort-files")
  no_sort_files: boolean = false;

  @doc("Show the count of matching lines for each file.")
  @short_name("-c")
  @long_name("--count")
  count: boolean = false;

  @doc("Show the count of every match for each file.")
  @long_name("--count-matches")
  count_matches: boolean = false;

  @doc("Print the paths with at least one match.")
  @short_name("-l")
  @long_name("--files-with-matches")
  files_with_matches: boolean = false;

  @doc("Print the paths that contain zero matches.")
  @long_name("--files-without-match")
  files_without_match: boolean = false;

  @doc("Show search results in a JSON Lines format.")
  @long_name("--json")
  json: boolean = false;

  @doc("Disable `--json`.")
  @long_name("--no-json")
  no_json: boolean = false;

  @doc("Show debug messages.")
  @long_name("--debug")
  debug: boolean = false;

  @doc("Suppress gitignore parse error messages.")
  @long_name("--no-ignore-messages")
  no_ignore_messages: boolean = false;

  @doc("Disable `--no-ignore-messages`.")
  @long_name("--ignore-messages")
  ignore_messages: boolean = false;

  @doc("Suppress some error messages.")
  @long_name("--no-messages")
  no_messages: boolean = false;

  @doc("Disable `--no-messages`.")
  @long_name("--messages")
  messages: boolean = false;

  @doc("Print statistics about the search.")
  @long_name("--stats")
  stats: boolean = false;

  @doc("Disable `--stats`.")
  @long_name("--no-stats")
  no_stats: boolean = false;

  @doc("Show trace messages.")
  @long_name("--trace")
  trace: boolean = false;

  @doc("Print each file that would be searched, without searching.")
  @long_name("--files")
  files: boolean = false;

  @doc("Generate a man page or a completion script and exit.")
  @long_name("--generate")
  generate?: RgGenerate;

  @doc("Never read configuration files.")
  @long_name("--no-config")
  no_config: boolean = false;

  @doc("Print the version of PCRE2 that ripgrep uses.")
  @long_name("--pcre2-version")
  pcre2_version: boolean = false;

  @doc("Show all supported file types.")
  @long_name("--type-list")
  type_list: boolean = false;

  @doc("Print ripgrep's version.")
  @short_name("-V")
  @long_name("--version")
  version: boolean = false;

  @doc("The regular expression to search for. Absent when `-e`, `-f`, `--files`, `--type-list`, `--generate`, `--pcre2-version`, `-h` or `-V` is given.")
  @unless(
    Rg.regexp,
    Rg.file,
    Rg.files,
    Rg.type_list,
    Rg.generate,
    Rg.pcre2_version,
    Rg.help,
    Rg.version
  )
  pattern?: string;

  @doc("The files or directories to search. The current directory is searched when there are none.")
  @effect(Access.READ)
  paths: Path[];
}
