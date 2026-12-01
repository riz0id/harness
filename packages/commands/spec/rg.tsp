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
  @switch(#["-z", "--search-zip"], #["--no-search-zip"])
  search_zip?: boolean;

  @doc("Search case sensitively.")
  @short_name("-s")
  @long_name("--case-sensitive")
  case_sensitive: boolean = false;

  @doc("Use CRLF line terminators.")
  @switch(#["--crlf"], #["--no-crlf"])
  crlf?: boolean;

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
  @switch(#["-F", "--fixed-strings"], #["--no-fixed-strings"])
  fixed_strings?: boolean;

  @doc("Case insensitive search.")
  @short_name("-i")
  @long_name("--ignore-case")
  ignore_case: boolean = false;

  @doc("Invert matching.")
  @switch(#["-v", "--invert-match"], #["--no-invert-match"])
  invert_match?: boolean;

  @doc("Show matches surrounded by line boundaries.")
  @short_name("-x")
  @long_name("--line-regexp")
  line_regexp: boolean = false;

  @doc("Limit the number of matching lines per file.")
  @short_name("-m")
  @long_name("--max-count")
  max_count?: int32;

  @doc("Search with memory maps when possible.")
  @switch(#["--mmap"], #["--no-mmap"])
  mmap?: boolean;

  @doc("Enable searching across multiple lines.")
  @switch(#["-U", "--multiline"], #["--no-multiline"])
  multiline?: boolean;

  @doc("Make `.` match line terminators.")
  @switch(#["--multiline-dotall"], #["--no-multiline-dotall"])
  multiline_dotall?: boolean;

  @doc("Disable Unicode mode when turned off.")
  @switch(#["--unicode"], #["--no-unicode"])
  unicode?: boolean;

  @doc("Use NUL as a line terminator.")
  @long_name("--null-data")
  null_data: boolean = false;

  @doc("Enable PCRE2 matching.")
  @switch(#["-P", "--pcre2"], #["--no-pcre2"])
  pcre2?: boolean;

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
  @switch(#["-a", "--text"], #["--no-text"])
  text?: boolean;

  @doc("Set the approximate number of threads to use.")
  @short_name("-j")
  @long_name("--threads")
  threads?: int32;

  @doc("Show matches surrounded by word boundaries.")
  @short_name("-w")
  @long_name("--word-regexp")
  word_regexp: boolean = false;

  @doc("Deprecated. Use PCRE2 if appropriate.")
  @switch(#["--auto-hybrid-regex"], #["--no-auto-hybrid-regex"])
  auto_hybrid_regex?: boolean;

  @doc("Deprecated. Disable Unicode mode for PCRE2 when turned off.")
  @switch(#["--pcre2-unicode"], #["--no-pcre2-unicode"])
  pcre2_unicode?: boolean;

  @doc("Search binary files.")
  @switch(#["--binary"], #["--no-binary"])
  binary?: boolean;

  @doc("Follow symbolic links.")
  @switch(#["-L", "--follow"], #["--no-follow"])
  follow?: boolean;

  @doc("Include or exclude file paths that match this glob.")
  @short_name("-g")
  @long_name("--glob")
  glob: string[];

  @doc("Process all glob patterns case insensitively.")
  @switch(#["--glob-case-insensitive"], #["--no-glob-case-insensitive"])
  glob_case_insensitive?: boolean;

  @doc("Search hidden files and directories.")
  @switch(#["-.", "--hidden"], #["--no-hidden"])
  hidden?: boolean;

  @doc("Include or exclude file paths that match this glob, case insensitively.")
  @long_name("--iglob")
  iglob: string[];

  @doc("Specify additional ignore files.")
  @long_name("--ignore-file")
  @effect(Access.READ)
  ignore_file: Path[];

  @doc("Process ignore files case insensitively.")
  @switch(#["--ignore-file-case-insensitive"], #["--no-ignore-file-case-insensitive"])
  ignore_file_case_insensitive?: boolean;

  @doc("Descend at most this many directories.")
  @short_name("-d")
  @long_name("--max-depth")
  max_depth?: int32;

  @doc("Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix.")
  @long_name("--max-filesize")
  max_filesize?: string;

  @doc("Do not use ignore files when turned off.")
  @switch(#["--ignore"], #["--no-ignore"])
  ignore?: boolean;

  @doc("Do not use `.ignore` or `.rgignore` files when turned off.")
  @switch(#["--ignore-dot"], #["--no-ignore-dot"])
  ignore_dot?: boolean;

  @doc("Do not use local exclusion files when turned off.")
  @switch(#["--ignore-exclude"], #["--no-ignore-exclude"])
  ignore_exclude?: boolean;

  @doc("Do not use `--ignore-file` arguments when turned off.")
  @switch(#["--ignore-files"], #["--no-ignore-files"])
  ignore_files?: boolean;

  @doc("Do not use global ignore files when turned off.")
  @switch(#["--ignore-global"], #["--no-ignore-global"])
  ignore_global?: boolean;

  @doc("Do not use ignore files in parent directories when turned off.")
  @switch(#["--ignore-parent"], #["--no-ignore-parent"])
  ignore_parent?: boolean;

  @doc("Do not use ignore files from source control when turned off.")
  @switch(#["--ignore-vcs"], #["--no-ignore-vcs"])
  ignore_vcs?: boolean;

  @doc("Use `.gitignore` outside of git repositories when turned off.")
  @switch(#["--require-git"], #["--no-require-git"])
  require_git?: boolean;

  @doc("Skip directories on other file systems.")
  @switch(#["--one-file-system"], #["--no-one-file-system"])
  one_file_system?: boolean;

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
  @switch(#["--block-buffered"], #["--no-block-buffered"])
  block_buffered?: boolean;

  @doc("Print the byte offset for each matching line.")
  @switch(#["-b", "--byte-offset"], #["--no-byte-offset"])
  byte_offset?: boolean;

  @doc("When to use color.")
  @long_name("--color")
  color?: RgColor;

  @doc("Configure color settings and styles.")
  @long_name("--colors")
  colors: string[];

  @doc("Show column numbers.")
  @switch(#["--column"], #["--no-column"])
  column?: boolean;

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
  @switch(#["--heading"], #["--no-heading"])
  heading?: boolean;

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
  @switch(#["--include-zero"], #["--no-include-zero"])
  include_zero?: boolean;

  @doc("Force line buffering.")
  @switch(#["--line-buffered"], #["--no-line-buffered"])
  line_buffered?: boolean;

  @doc("Show line numbers, or suppress them when turned off.")
  @switch(#["-n", "--line-number"], #["-N", "--no-line-number"])
  line_number?: boolean;

  @doc("Omit lines longer than this many bytes.")
  @short_name("-M")
  @long_name("--max-columns")
  max_columns?: int32;

  @doc("Show a preview for lines exceeding the `--max-columns` limit.")
  @switch(#["--max-columns-preview"], #["--no-max-columns-preview"])
  max_columns_preview?: boolean;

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
  @switch(#["--trim"], #["--no-trim"])
  trim?: boolean;

  @doc("Print results in a vim compatible format.")
  @long_name("--vimgrep")
  vimgrep: boolean = false;

  @doc("Print the file path with each matching line, or never print it when turned off.")
  @switch(#["-H", "--with-filename"], #["-I", "--no-filename"])
  with_filename?: boolean;

  @doc("Deprecated. Sort results by file path.")
  @switch(#["--sort-files"], #["--no-sort-files"])
  sort_files?: boolean;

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
  @switch(#["--json"], #["--no-json"])
  json?: boolean;

  @doc("Show debug messages.")
  @long_name("--debug")
  debug: boolean = false;

  @doc("Suppress gitignore parse error messages when turned off.")
  @switch(#["--ignore-messages"], #["--no-ignore-messages"])
  ignore_messages?: boolean;

  @doc("Suppress some error messages when turned off.")
  @switch(#["--messages"], #["--no-messages"])
  messages?: boolean;

  @doc("Print statistics about the search.")
  @switch(#["--stats"], #["--no-stats"])
  stats?: boolean;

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
