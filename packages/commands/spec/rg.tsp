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
  @argument("-e", "--regexp")
  regexp: string[];

  @doc("Search for patterns from this file.")
  @argument("-f", "--file")
  @effect(Access.READ)
  file: Path[];

  @doc("Search the output of this command for each path.")
  @argument("--pre")
  pre?: string;

  @doc("Disable a previous `--pre`.")
  @variant(#{ `true`: #["--no-pre"] })
  no_pre: boolean = false;

  @doc("Include or exclude files from a preprocessor.")
  @argument("--pre-glob")
  pre_glob: string[];

  @doc("Search in compressed files.")
  @variant(#{ `true`: #["-z", "--search-zip"], `false`: #["--no-search-zip"] })
  search_zip?: boolean;

  @doc("Search case sensitively.")
  @variant(#{ `true`: #["-s", "--case-sensitive"] })
  case_sensitive: boolean = false;

  @doc("Use CRLF line terminators.")
  @variant(#{ `true`: #["--crlf"], `false`: #["--no-crlf"] })
  crlf?: boolean;

  @doc("The upper size limit of the regex DFA, as a number with an optional `K`, `M` or `G` suffix.")
  @argument("--dfa-size-limit")
  dfa_size_limit?: string;

  @doc("Specify the text encoding of files to search.")
  @argument("-E", "--encoding")
  encoding?: string;

  @doc("Disable a previous `--encoding`.")
  @variant(#{ `true`: #["--no-encoding"] })
  no_encoding: boolean = false;

  @doc("Specify which regex engine to use.")
  @argument("--engine")
  engine?: RgEngine;

  @doc("Treat all patterns as literals.")
  @variant(#{ `true`: #["-F", "--fixed-strings"], `false`: #["--no-fixed-strings"] })
  fixed_strings?: boolean;

  @doc("Case insensitive search.")
  @variant(#{ `true`: #["-i", "--ignore-case"] })
  ignore_case: boolean = false;

  @doc("Invert matching.")
  @variant(#{ `true`: #["-v", "--invert-match"], `false`: #["--no-invert-match"] })
  invert_match?: boolean;

  @doc("Show matches surrounded by line boundaries.")
  @variant(#{ `true`: #["-x", "--line-regexp"] })
  line_regexp: boolean = false;

  @doc("Limit the number of matching lines per file.")
  @argument("-m", "--max-count")
  max_count?: int32;

  @doc("Search with memory maps when possible.")
  @variant(#{ `true`: #["--mmap"], `false`: #["--no-mmap"] })
  mmap?: boolean;

  @doc("Enable searching across multiple lines.")
  @variant(#{ `true`: #["-U", "--multiline"], `false`: #["--no-multiline"] })
  multiline?: boolean;

  @doc("Make `.` match line terminators.")
  @variant(#{ `true`: #["--multiline-dotall"], `false`: #["--no-multiline-dotall"] })
  multiline_dotall?: boolean;

  @doc("Disable Unicode mode when turned off.")
  @variant(#{ `true`: #["--unicode"], `false`: #["--no-unicode"] })
  unicode?: boolean;

  @doc("Use NUL as a line terminator.")
  @variant(#{ `true`: #["--null-data"] })
  null_data: boolean = false;

  @doc("Enable PCRE2 matching.")
  @variant(#{ `true`: #["-P", "--pcre2"], `false`: #["--no-pcre2"] })
  pcre2?: boolean;

  @doc("The size limit of the compiled regex, as a number with an optional `K`, `M` or `G` suffix.")
  @argument("--regex-size-limit")
  regex_size_limit?: string;

  @doc("Search case insensitively if the pattern is all lowercase, and case sensitively otherwise.")
  @variant(#{ `true`: #["-S", "--smart-case"] })
  smart_case: boolean = false;

  @doc("Stop searching a file after a non-matching line that follows a match.")
  @variant(#{ `true`: #["--stop-on-nonmatch"] })
  stop_on_nonmatch: boolean = false;

  @doc("Search binary files as if they were text.")
  @variant(#{ `true`: #["-a", "--text"], `false`: #["--no-text"] })
  text?: boolean;

  @doc("Set the approximate number of threads to use.")
  @argument("-j", "--threads")
  threads?: int32;

  @doc("Show matches surrounded by word boundaries.")
  @variant(#{ `true`: #["-w", "--word-regexp"] })
  word_regexp: boolean = false;

  @doc("Deprecated. Use PCRE2 if appropriate.")
  @variant(#{ `true`: #["--auto-hybrid-regex"], `false`: #["--no-auto-hybrid-regex"] })
  auto_hybrid_regex?: boolean;

  @doc("Deprecated. Disable Unicode mode for PCRE2 when turned off.")
  @variant(#{ `true`: #["--pcre2-unicode"], `false`: #["--no-pcre2-unicode"] })
  pcre2_unicode?: boolean;

  @doc("Search binary files.")
  @variant(#{ `true`: #["--binary"], `false`: #["--no-binary"] })
  binary?: boolean;

  @doc("Follow symbolic links.")
  @variant(#{ `true`: #["-L", "--follow"], `false`: #["--no-follow"] })
  follow?: boolean;

  @doc("Include or exclude file paths that match this glob.")
  @argument("-g", "--glob")
  glob: string[];

  @doc("Process all glob patterns case insensitively.")
  @variant(#{ `true`: #["--glob-case-insensitive"], `false`: #["--no-glob-case-insensitive"] })
  glob_case_insensitive?: boolean;

  @doc("Search hidden files and directories.")
  @variant(#{ `true`: #["-.", "--hidden"], `false`: #["--no-hidden"] })
  hidden?: boolean;

  @doc("Include or exclude file paths that match this glob, case insensitively.")
  @argument("--iglob")
  iglob: string[];

  @doc("Specify additional ignore files.")
  @argument("--ignore-file")
  @effect(Access.READ)
  ignore_file: Path[];

  @doc("Process ignore files case insensitively.")
  @variant(#{ `true`: #["--ignore-file-case-insensitive"], `false`: #["--no-ignore-file-case-insensitive"] })
  ignore_file_case_insensitive?: boolean;

  @doc("Descend at most this many directories.")
  @argument("-d", "--max-depth")
  max_depth?: int32;

  @doc("Ignore files larger than this size, as a number with an optional `K`, `M` or `G` suffix.")
  @argument("--max-filesize")
  max_filesize?: string;

  @doc("Do not use ignore files when turned off.")
  @variant(#{ `true`: #["--ignore"], `false`: #["--no-ignore"] })
  ignore?: boolean;

  @doc("Do not use `.ignore` or `.rgignore` files when turned off.")
  @variant(#{ `true`: #["--ignore-dot"], `false`: #["--no-ignore-dot"] })
  ignore_dot?: boolean;

  @doc("Do not use local exclusion files when turned off.")
  @variant(#{ `true`: #["--ignore-exclude"], `false`: #["--no-ignore-exclude"] })
  ignore_exclude?: boolean;

  @doc("Do not use `--ignore-file` arguments when turned off.")
  @variant(#{ `true`: #["--ignore-files"], `false`: #["--no-ignore-files"] })
  ignore_files?: boolean;

  @doc("Do not use global ignore files when turned off.")
  @variant(#{ `true`: #["--ignore-global"], `false`: #["--no-ignore-global"] })
  ignore_global?: boolean;

  @doc("Do not use ignore files in parent directories when turned off.")
  @variant(#{ `true`: #["--ignore-parent"], `false`: #["--no-ignore-parent"] })
  ignore_parent?: boolean;

  @doc("Do not use ignore files from source control when turned off.")
  @variant(#{ `true`: #["--ignore-vcs"], `false`: #["--no-ignore-vcs"] })
  ignore_vcs?: boolean;

  @doc("Use `.gitignore` outside of git repositories when turned off.")
  @variant(#{ `true`: #["--require-git"], `false`: #["--no-require-git"] })
  require_git?: boolean;

  @doc("Skip directories on other file systems.")
  @variant(#{ `true`: #["--one-file-system"], `false`: #["--no-one-file-system"] })
  one_file_system?: boolean;

  @doc("Only search files matching this type.")
  @argument("-t", "--type")
  file_type: string[];

  @doc("Do not search files matching this type.")
  @argument("-T", "--type-not")
  file_type_not: string[];

  @doc("Add a new glob for a file type.")
  @argument("--type-add")
  type_add: string[];

  @doc("Clear globs for a file type.")
  @argument("--type-clear")
  type_clear: string[];

  @doc("Reduce the level of smart filtering. May be given up to three times.")
  @variant(#{ `true`: #["-u", "--unrestricted"] })
  unrestricted: boolean = false;

  @doc("Show this many lines after each match.")
  @argument("-A", "--after-context")
  after_context?: int32;

  @doc("Show this many lines before each match.")
  @argument("-B", "--before-context")
  before_context?: int32;

  @doc("Force block buffering.")
  @variant(#{ `true`: #["--block-buffered"], `false`: #["--no-block-buffered"] })
  block_buffered?: boolean;

  @doc("Print the byte offset for each matching line.")
  @variant(#{ `true`: #["-b", "--byte-offset"], `false`: #["--no-byte-offset"] })
  byte_offset?: boolean;

  @doc("When to use color.")
  @argument("--color")
  color?: RgColor;

  @doc("Configure color settings and styles.")
  @argument("--colors")
  colors: string[];

  @doc("Show column numbers.")
  @variant(#{ `true`: #["--column"], `false`: #["--no-column"] })
  column?: boolean;

  @doc("Show this many lines before and after each match.")
  @argument("-C", "--context")
  context?: int32;

  @doc("Set the separator for contextual chunks.")
  @argument("--context-separator")
  context_separator?: string;

  @doc("Do not print a separator for contextual chunks.")
  @variant(#{ `true`: #["--no-context-separator"] })
  no_context_separator: boolean = false;

  @doc("Set the field context separator.")
  @argument("--field-context-separator")
  field_context_separator?: string;

  @doc("Set the field match separator.")
  @argument("--field-match-separator")
  field_match_separator?: string;

  @doc("Print matches grouped by each file.")
  @variant(#{ `true`: #["--heading"], `false`: #["--no-heading"] })
  heading?: boolean;

  @doc("Show help output.")
  @variant(#{ `true`: #["-h", "--help"] })
  help: boolean = false;

  @doc("Run this program to get this system's hostname.")
  @argument("--hostname-bin")
  hostname_bin?: string;

  @doc("Set the format of hyperlinks.")
  @argument("--hyperlink-format")
  hyperlink_format?: string;

  @doc("Include zero matches in summary output.")
  @variant(#{ `true`: #["--include-zero"], `false`: #["--no-include-zero"] })
  include_zero?: boolean;

  @doc("Force line buffering.")
  @variant(#{ `true`: #["--line-buffered"], `false`: #["--no-line-buffered"] })
  line_buffered?: boolean;

  @doc("Show line numbers, or suppress them when turned off.")
  @variant(#{ `true`: #["-n", "--line-number"], `false`: #["-N", "--no-line-number"] })
  line_number?: boolean;

  @doc("Omit lines longer than this many bytes.")
  @argument("-M", "--max-columns")
  max_columns?: int32;

  @doc("Show a preview for lines exceeding the `--max-columns` limit.")
  @variant(#{ `true`: #["--max-columns-preview"], `false`: #["--no-max-columns-preview"] })
  max_columns_preview?: boolean;

  @doc("Print a NUL byte after file paths.")
  @variant(#{ `true`: #["-0", "--null"] })
  null: boolean = false;

  @doc("Print only matched parts of a line.")
  @variant(#{ `true`: #["-o", "--only-matching"] })
  only_matching: boolean = false;

  @doc("Set the path separator for printing paths.")
  @argument("--path-separator")
  path_separator?: string;

  @doc("Print both matching and non-matching lines.")
  @variant(#{ `true`: #["--passthru"] })
  passthru: boolean = false;

  @doc("Alias for `--color=always --heading --line-number`.")
  @variant(#{ `true`: #["-p", "--pretty"] })
  pretty: boolean = false;

  @doc("Do not print anything to stdout.")
  @variant(#{ `true`: #["-q", "--quiet"] })
  quiet: boolean = false;

  @doc("Replace matches with this text.")
  @argument("-r", "--replace")
  replace?: string;

  @doc("Sort results in ascending order.")
  @argument("--sort")
  sort?: RgSort;

  @doc("Sort results in descending order.")
  @argument("--sortr")
  sortr?: RgSort;

  @doc("Trim prefix whitespace from matches.")
  @variant(#{ `true`: #["--trim"], `false`: #["--no-trim"] })
  trim?: boolean;

  @doc("Print results in a vim compatible format.")
  @variant(#{ `true`: #["--vimgrep"] })
  vimgrep: boolean = false;

  @doc("Print the file path with each matching line, or never print it when turned off.")
  @variant(#{ `true`: #["-H", "--with-filename"], `false`: #["-I", "--no-filename"] })
  with_filename?: boolean;

  @doc("Deprecated. Sort results by file path.")
  @variant(#{ `true`: #["--sort-files"], `false`: #["--no-sort-files"] })
  sort_files?: boolean;

  @doc("Show the count of matching lines for each file.")
  @variant(#{ `true`: #["-c", "--count"] })
  count: boolean = false;

  @doc("Show the count of every match for each file.")
  @variant(#{ `true`: #["--count-matches"] })
  count_matches: boolean = false;

  @doc("Print the paths with at least one match.")
  @variant(#{ `true`: #["-l", "--files-with-matches"] })
  files_with_matches: boolean = false;

  @doc("Print the paths that contain zero matches.")
  @variant(#{ `true`: #["--files-without-match"] })
  files_without_match: boolean = false;

  @doc("Show search results in a JSON Lines format.")
  @variant(#{ `true`: #["--json"], `false`: #["--no-json"] })
  json?: boolean;

  @doc("Show debug messages.")
  @variant(#{ `true`: #["--debug"] })
  debug: boolean = false;

  @doc("Suppress gitignore parse error messages when turned off.")
  @variant(#{ `true`: #["--ignore-messages"], `false`: #["--no-ignore-messages"] })
  ignore_messages?: boolean;

  @doc("Suppress some error messages when turned off.")
  @variant(#{ `true`: #["--messages"], `false`: #["--no-messages"] })
  messages?: boolean;

  @doc("Print statistics about the search.")
  @variant(#{ `true`: #["--stats"], `false`: #["--no-stats"] })
  stats?: boolean;

  @doc("Show trace messages.")
  @variant(#{ `true`: #["--trace"] })
  trace: boolean = false;

  @doc("Print each file that would be searched, without searching.")
  @variant(#{ `true`: #["--files"] })
  files: boolean = false;

  @doc("Generate a man page or a completion script and exit.")
  @argument("--generate")
  generate?: RgGenerate;

  @doc("Never read configuration files.")
  @variant(#{ `true`: #["--no-config"] })
  no_config: boolean = false;

  @doc("Print the version of PCRE2 that ripgrep uses.")
  @variant(#{ `true`: #["--pcre2-version"] })
  pcre2_version: boolean = false;

  @doc("Show all supported file types.")
  @variant(#{ `true`: #["--type-list"] })
  type_list: boolean = false;

  @doc("Print ripgrep's version.")
  @variant(#{ `true`: #["-V", "--version"] })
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
