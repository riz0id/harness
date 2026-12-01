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
  @short_name("-E")
  @long_name("--extended-regexp")
  extended_regexp: boolean = false;

  @doc("Patterns are strings.")
  @short_name("-F")
  @long_name("--fixed-strings")
  fixed_strings: boolean = false;

  @doc("Patterns are basic regular expressions.")
  @short_name("-G")
  @long_name("--basic-regexp")
  basic_regexp: boolean = false;

  @doc("Patterns are Perl regular expressions.")
  @short_name("-P")
  @long_name("--perl-regexp")
  perl_regexp: boolean = false;

  @doc("Use these patterns for matching.")
  @short_name("-e")
  @long_name("--regexp")
  regexp: string[];

  @doc("Take patterns from this file.")
  @short_name("-f")
  @long_name("--file")
  @effect(Access.READ)
  file: Path[];

  @doc("Ignore case distinctions in patterns and data.")
  @short_name("-i")
  @long_name("--ignore-case")
  ignore_case: boolean = false;

  @doc("Do not ignore case distinctions.")
  @long_name("--no-ignore-case")
  no_ignore_case: boolean = false;

  @doc("Match only whole words.")
  @short_name("-w")
  @long_name("--word-regexp")
  word_regexp: boolean = false;

  @doc("Match only whole lines.")
  @short_name("-x")
  @long_name("--line-regexp")
  line_regexp: boolean = false;

  @doc("A data line ends in a 0 byte, not a newline.")
  @short_name("-z")
  @long_name("--null-data")
  null_data: boolean = false;

  @doc("Suppress error messages.")
  @short_name("-s")
  @long_name("--no-messages")
  no_messages: boolean = false;

  @doc("Select non-matching lines.")
  @short_name("-v")
  @long_name("--invert-match")
  invert_match: boolean = false;

  @doc("Display version information and exit.")
  @short_name("-V")
  @long_name("--version")
  version: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Stop after this many selected lines.")
  @short_name("-m")
  @long_name("--max-count")
  max_count?: int32;

  @doc("Print the byte offset with output lines.")
  @short_name("-b")
  @long_name("--byte-offset")
  byte_offset: boolean = false;

  @doc("Print the line number with output lines.")
  @short_name("-n")
  @long_name("--line-number")
  line_number: boolean = false;

  @doc("Flush output on every line.")
  @long_name("--line-buffered")
  line_buffered: boolean = false;

  @doc("Print the file name with output lines.")
  @short_name("-H")
  @long_name("--with-filename")
  with_filename: boolean = false;

  @doc("Suppress the file name prefix on output.")
  @short_name("-h")
  @long_name("--no-filename")
  no_filename: boolean = false;

  @doc("Use this label as the standard input file name prefix.")
  @long_name("--label")
  label?: string;

  @doc("Show only nonempty parts of lines that match.")
  @short_name("-o")
  @long_name("--only-matching")
  only_matching: boolean = false;

  @doc("Suppress all normal output.")
  @short_name("-q")
  @long_name("--quiet", "--silent")
  quiet: boolean = false;

  @doc("Assume that binary files are of this type.")
  @long_name("--binary-files")
  binary_files?: GrepBinaryFiles;

  @doc("Equivalent to `--binary-files=text`.")
  @short_name("-a")
  @long_name("--text")
  text: boolean = false;

  @doc("Equivalent to `--binary-files=without-match`.")
  @short_name("-I")
  binary_files_without_match: boolean = false;

  @doc("How to handle directories.")
  @short_name("-d")
  @long_name("--directories")
  directories?: GrepDirectories;

  @doc("How to handle devices, FIFOs and sockets.")
  @short_name("-D")
  @long_name("--devices")
  devices?: GrepDevices;

  @doc("Like `--directories=recurse`.")
  @short_name("-r")
  @long_name("--recursive")
  recursive: boolean = false;

  @doc("Like `--recursive`, but follow all symbolic links.")
  @short_name("-R")
  @long_name("--dereference-recursive")
  dereference_recursive: boolean = false;

  @doc("Search only files that match this file pattern.")
  @long_name("--include")
  include: string[];

  @doc("Skip files that match this file pattern.")
  @long_name("--exclude")
  exclude: string[];

  @doc("Skip files that match any file pattern from this file.")
  @long_name("--exclude-from")
  @effect(Access.READ)
  exclude_from: Path[];

  @doc("Skip directories that match this file pattern.")
  @long_name("--exclude-dir")
  exclude_dir: string[];

  @doc("Print only names of files with no selected lines.")
  @short_name("-L")
  @long_name("--files-without-match")
  files_without_match: boolean = false;

  @doc("Print only names of files with selected lines.")
  @short_name("-l")
  @long_name("--files-with-matches")
  files_with_matches: boolean = false;

  @doc("Print only a count of selected lines per file.")
  @short_name("-c")
  @long_name("--count")
  count: boolean = false;

  @doc("Make tabs line up.")
  @short_name("-T")
  @long_name("--initial-tab")
  initial_tab: boolean = false;

  @doc("Print a 0 byte after each file name.")
  @short_name("-Z")
  @long_name("--null")
  null: boolean = false;

  @doc("Print this many lines of leading context.")
  @short_name("-B")
  @long_name("--before-context")
  before_context?: int32;

  @doc("Print this many lines of trailing context.")
  @short_name("-A")
  @long_name("--after-context")
  after_context?: int32;

  @doc("Print this many lines of output context.")
  @short_name("-C")
  @long_name("--context")
  context?: int32;

  @doc("Print this separator on a line between matches with context.")
  @long_name("--group-separator")
  group_separator?: string;

  @doc("Do not print a separator for matches with context.")
  @long_name("--no-group-separator")
  no_group_separator: boolean = false;

  @doc("Use markers to highlight the matching strings when this condition holds.")
  @long_name("--color", "--colour")
  color?: GrepWhen;

  @doc("Do not strip CR characters at the end of lines.")
  @short_name("-U")
  @long_name("--binary")
  binary: boolean = false;

  @doc("The patterns to search for, separated by newlines. Absent when `-e`, `-f`, `--help` or `-V` is given.")
  @unless(Grep.regexp, Grep.file, Grep.help, Grep.version)
  patterns?: string;

  @doc("The files to search. Standard input is searched when there are none, or the working directory with `-r`.")
  @effect(Access.READ)
  files: Path[];
}
