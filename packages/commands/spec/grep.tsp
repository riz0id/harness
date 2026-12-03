import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

union GrepBinaryFiles {
  "binary",
  "text",
  "without-match",
}

union GrepDirectories {
  "read",
  "recurse",
  "skip",
}

union GrepDevices {
  "read",
  "skip",
}

union GrepWhen {
  "always",
  "never",
  "auto",
}

@doc("Search files for lines that match patterns, as GNU `grep` does.")
@command("grep")
model Grep {
  @doc("Patterns are extended regular expressions.")
  @variant(#{ `true`: #["-E", "--extended-regexp"] })
  extended_regexp: boolean = false;

  @doc("Patterns are strings.")
  @variant(#{ `true`: #["-F", "--fixed-strings"] })
  fixed_strings: boolean = false;

  @doc("Patterns are basic regular expressions.")
  @variant(#{ `true`: #["-G", "--basic-regexp"] })
  basic_regexp: boolean = false;

  @doc("Patterns are Perl regular expressions.")
  @variant(#{ `true`: #["-P", "--perl-regexp"] })
  perl_regexp: boolean = false;

  @doc("Use these patterns for matching.")
  @argument("-e", "--regexp")
  regexp: string[];

  @doc("Take patterns from this file.")
  @argument("-f", "--file")
  @effect(Access.READ)
  file: Path[];

  @doc("Ignore case distinctions in patterns and data, or do not ignore them when turned off.")
  @variant(#{ `true`: #["-i", "--ignore-case"], `false`: #["--no-ignore-case"] })
  ignore_case?: boolean;

  @doc("Match only whole words.")
  @variant(#{ `true`: #["-w", "--word-regexp"] })
  word_regexp: boolean = false;

  @doc("Match only whole lines.")
  @variant(#{ `true`: #["-x", "--line-regexp"] })
  line_regexp: boolean = false;

  @doc("A data line ends in a 0 byte, not a newline.")
  @variant(#{ `true`: #["-z", "--null-data"] })
  null_data: boolean = false;

  @doc("Suppress error messages.")
  @variant(#{ `true`: #["-s", "--no-messages"] })
  no_messages: boolean = false;

  @doc("Select non-matching lines.")
  @variant(#{ `true`: #["-v", "--invert-match"] })
  invert_match: boolean = false;

  @doc("Display version information and exit.")
  @variant(#{ `true`: #["-V", "--version"] })
  version: boolean = false;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Stop after this many selected lines.")
  @argument("-m", "--max-count")
  max_count?: int32;

  @doc("Print the byte offset with output lines.")
  @variant(#{ `true`: #["-b", "--byte-offset"] })
  byte_offset: boolean = false;

  @doc("Print the line number with output lines.")
  @variant(#{ `true`: #["-n", "--line-number"] })
  line_number: boolean = false;

  @doc("Flush output on every line.")
  @variant(#{ `true`: #["--line-buffered"] })
  line_buffered: boolean = false;

  @doc("Print the file name with output lines.")
  @variant(#{ `true`: #["-H", "--with-filename"] })
  with_filename: boolean = false;

  @doc("Suppress the file name prefix on output.")
  @variant(#{ `true`: #["-h", "--no-filename"] })
  no_filename: boolean = false;

  @doc("Use this label as the standard input file name prefix.")
  @argument("--label")
  label?: string;

  @doc("Show only nonempty parts of lines that match.")
  @variant(#{ `true`: #["-o", "--only-matching"] })
  only_matching: boolean = false;

  @doc("Suppress all normal output.")
  @variant(#{ `true`: #["-q", "--quiet", "--silent"] })
  quiet: boolean = false;

  @doc("Assume that binary files are of this type.")
  @argument("--binary-files")
  binary_files?: GrepBinaryFiles;

  @doc("Equivalent to `--binary-files=text`.")
  @variant(#{ `true`: #["-a", "--text"] })
  text: boolean = false;

  @doc("Equivalent to `--binary-files=without-match`.")
  @variant(#{ `true`: #["-I"] })
  binary_files_without_match: boolean = false;

  @doc("How to handle directories.")
  @argument("-d", "--directories")
  directories?: GrepDirectories;

  @doc("How to handle devices, FIFOs and sockets.")
  @argument("-D", "--devices")
  devices?: GrepDevices;

  @doc("Like `--directories=recurse`.")
  @variant(#{ `true`: #["-r", "--recursive"] })
  recursive: boolean = false;

  @doc("Like `--recursive`, but follow all symbolic links.")
  @variant(#{ `true`: #["-R", "--dereference-recursive"] })
  dereference_recursive: boolean = false;

  @doc("Search only files that match this file pattern.")
  @argument("--include")
  include: string[];

  @doc("Skip files that match this file pattern.")
  @argument("--exclude")
  exclude: string[];

  @doc("Skip files that match any file pattern from this file.")
  @argument("--exclude-from")
  @effect(Access.READ)
  exclude_from: Path[];

  @doc("Skip directories that match this file pattern.")
  @argument("--exclude-dir")
  exclude_dir: string[];

  @doc("Print only names of files with no selected lines.")
  @variant(#{ `true`: #["-L", "--files-without-match"] })
  files_without_match: boolean = false;

  @doc("Print only names of files with selected lines.")
  @variant(#{ `true`: #["-l", "--files-with-matches"] })
  files_with_matches: boolean = false;

  @doc("Print only a count of selected lines per file.")
  @variant(#{ `true`: #["-c", "--count"] })
  count: boolean = false;

  @doc("Make tabs line up.")
  @variant(#{ `true`: #["-T", "--initial-tab"] })
  initial_tab: boolean = false;

  @doc("Print a 0 byte after each file name.")
  @variant(#{ `true`: #["-Z", "--null"] })
  null: boolean = false;

  @doc("Print this many lines of leading context.")
  @argument("-B", "--before-context")
  before_context?: int32;

  @doc("Print this many lines of trailing context.")
  @argument("-A", "--after-context")
  after_context?: int32;

  @doc("Print this many lines of output context.")
  @argument("-C", "--context")
  context?: int32;

  @doc("Print this separator on a line between matches with context.")
  @argument("--group-separator")
  group_separator?: string;

  @doc("Do not print a separator for matches with context.")
  @variant(#{ `true`: #["--no-group-separator"] })
  no_group_separator: boolean = false;

  @doc("Use markers to highlight the matching strings when this condition holds.")
  @argument("--color", "--colour")
  color?: GrepWhen;

  @doc("Do not strip CR characters at the end of lines.")
  @variant(#{ `true`: #["-U", "--binary"] })
  binary: boolean = false;

  @doc("The patterns to search for, separated by newlines. Absent when `-e`, `-f`, `--help` or `-V` is given.")
  @unless(Grep.regexp, Grep.file, Grep.help, Grep.version)
  patterns?: string;

  @doc("The files to search. Standard input is searched when there are none, or the working directory with `-r`.")
  @effect(Access.READ)
  files: Path[];
}
