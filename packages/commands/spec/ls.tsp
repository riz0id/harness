import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

union LsWhen {
  "always",
  "yes",
  "force",
  "never",
  "no",
  "none",
  "auto",
  "tty",
  "if-tty",
}

union LsFormat {
  "across",
  "commas",
  "horizontal",
  "long",
  "single-column",
  "verbose",
  "vertical",
}

union LsIndicatorStyle {
  "none",
  "slash",
  "file-type",
  "classify",
}

union LsQuotingStyle {
  "literal",
  "locale",
  "shell",
  "shell-always",
  "shell-escape",
  "shell-escape-always",
  "c",
  "escape",
}

union LsSort {
  "none",
  "size",
  "time",
  "version",
  "extension",
  "name",
  "width",
}

union LsTime {
  "atime",
  "access",
  "use",
  "ctime",
  "status",
  "mtime",
  "modification",
  "birth",
  "creation",
}

@doc("List information about files, as GNU coreutils `ls` does.")
@command("ls")
model Ls {
  @doc("Do not ignore entries starting with `.`.")
  @short_name("-a")
  @long_name("--all")
  all: boolean = false;

  @doc("Do not list implied `.` and `..`.")
  @short_name("-A")
  @long_name("--almost-all")
  almost_all: boolean = false;

  @doc("With `-l`, print the author of each file.")
  @long_name("--author")
  author: boolean = false;

  @doc("Print C-style escapes for nongraphic characters.")
  @short_name("-b")
  @long_name("--escape")
  escape: boolean = false;

  @doc("With `-l`, scale sizes by this size when printing them.")
  @long_name("--block-size")
  block_size?: string;

  @doc("Do not list implied entries ending with `~`.")
  @short_name("-B")
  @long_name("--ignore-backups")
  ignore_backups: boolean = false;

  @doc("Sort by, or show, the time of last change of file status information.")
  @short_name("-c")
  change_time: boolean = false;

  @doc("List entries by columns.")
  @short_name("-C")
  columns: boolean = false;

  @doc("Color the output when this condition holds.")
  @long_name("--color")
  color?: LsWhen;

  @doc("List directories themselves, not their contents.")
  @short_name("-d")
  @long_name("--directory")
  directory: boolean = false;

  @doc("Generate output designed for Emacs' dired mode.")
  @short_name("-D")
  @long_name("--dired")
  dired: boolean = false;

  @doc("Same as `-a -U`.")
  @short_name("-f")
  unsorted_all: boolean = false;

  @doc("Append an indicator (one of `*/=>@|`) to entries.")
  @short_name("-F")
  classify: boolean = false;

  @doc("Append an indicator (one of `*/=>@|`) to entries when this condition holds.")
  @long_name("--classify")
  classify_when?: LsWhen;

  @doc("Like `--classify`, except do not append `*`.")
  @long_name("--file-type")
  file_type: boolean = false;

  @doc("Print across (`-x`), with commas (`-m`), horizontal (`-x`), long (`-l`), single-column (`-1`), verbose (`-l`) or vertical (`-C`).")
  @long_name("--format")
  format?: LsFormat;

  @doc("Like `-l --time-style=full-iso`.")
  @long_name("--full-time")
  full_time: boolean = false;

  @doc("Like `-l`, but do not list the owner.")
  @short_name("-g")
  long_without_owner: boolean = false;

  @doc("Group directories before files.")
  @long_name("--group-directories-first")
  group_directories_first: boolean = false;

  @doc("In a long listing, do not print group names.")
  @short_name("-G")
  @long_name("--no-group")
  no_group: boolean = false;

  @doc("With `-l` and `-s`, print sizes like 1K 234M 2G.")
  @short_name("-h")
  @long_name("--human-readable")
  human_readable: boolean = false;

  @doc("Like `--human-readable`, but use powers of 1000, not 1024.")
  @long_name("--si")
  si: boolean = false;

  @doc("Follow symbolic links listed on the command line.")
  @short_name("-H")
  @long_name("--dereference-command-line")
  dereference_command_line: boolean = false;

  @doc("Follow each command line symbolic link that points to a directory.")
  @long_name("--dereference-command-line-symlink-to-dir")
  dereference_command_line_symlink_to_dir: boolean = false;

  @doc("Do not list implied entries matching this shell pattern. Overridden by `-a` or `-A`.")
  @long_name("--hide")
  hide: string[];

  @doc("Hyperlink file names when this condition holds.")
  @long_name("--hyperlink")
  hyperlink?: LsWhen;

  @doc("Append an indicator with this style to entry names: none, slash (`-p`), file-type (`--file-type`) or classify (`-F`).")
  @long_name("--indicator-style")
  indicator_style?: LsIndicatorStyle;

  @doc("Print the index number of each file.")
  @short_name("-i")
  @long_name("--inode")
  inode: boolean = false;

  @doc("Do not list implied entries matching this shell pattern.")
  @short_name("-I")
  @long_name("--ignore")
  ignore: string[];

  @doc("Default to 1024-byte blocks for file system usage.")
  @short_name("-k")
  @long_name("--kibibytes")
  kibibytes: boolean = false;

  @doc("Use a long listing format.")
  @short_name("-l")
  long: boolean = false;

  @doc("When showing file information for a symbolic link, show information for the file the link references.")
  @short_name("-L")
  @long_name("--dereference")
  dereference: boolean = false;

  @doc("Fill width with a comma-separated list of entries.")
  @short_name("-m")
  commas: boolean = false;

  @doc("Like `-l`, but list numeric user and group IDs.")
  @short_name("-n")
  @long_name("--numeric-uid-gid")
  numeric_uid_gid: boolean = false;

  @doc("Print entry names without quoting.")
  @short_name("-N")
  @long_name("--literal")
  literal: boolean = false;

  @doc("Like `-l`, but do not list group information.")
  @short_name("-o")
  long_without_group: boolean = false;

  @doc("Append `/` to directories.")
  @short_name("-p")
  indicator_slash: boolean = false;

  @doc("Print `?` instead of nongraphic characters.")
  @short_name("-q")
  @long_name("--hide-control-chars")
  hide_control_chars: boolean = false;

  @doc("Show nongraphic characters as-is.")
  @long_name("--show-control-chars")
  show_control_chars: boolean = false;

  @doc("Enclose entry names in double quotes.")
  @short_name("-Q")
  @long_name("--quote-name")
  quote_name: boolean = false;

  @doc("Use this quoting style for entry names.")
  @long_name("--quoting-style")
  quoting_style?: LsQuotingStyle;

  @doc("Reverse order while sorting.")
  @short_name("-r")
  @long_name("--reverse")
  reverse: boolean = false;

  @doc("List subdirectories recursively.")
  @short_name("-R")
  @long_name("--recursive")
  recursive: boolean = false;

  @doc("Print the allocated size of each file, in blocks.")
  @short_name("-s")
  @long_name("--size")
  size: boolean = false;

  @doc("Sort by file size, largest first.")
  @short_name("-S")
  sort_by_size: boolean = false;

  @doc("Sort by this word instead of name: none (`-U`), size (`-S`), time (`-t`), version (`-v`), extension (`-X`), name or width.")
  @long_name("--sort")
  sort?: LsSort;

  @doc("Select which timestamp is used to display or sort.")
  @long_name("--time")
  time?: LsTime;

  @doc("The time and date format with `-l`.")
  @long_name("--time-style")
  time_style?: string;

  @doc("Sort by time, newest first.")
  @short_name("-t")
  sort_by_time: boolean = false;

  @doc("Assume tab stops at each of this many columns instead of 8.")
  @short_name("-T")
  @long_name("--tabsize")
  tabsize?: int32;

  @doc("Sort by, or show, access time.")
  @short_name("-u")
  access_time: boolean = false;

  @doc("Do not sort directory entries.")
  @short_name("-U")
  unsorted: boolean = false;

  @doc("Natural sort of version numbers within text.")
  @short_name("-v")
  sort_by_version: boolean = false;

  @doc("Set the output width to this many columns. 0 means no limit.")
  @short_name("-w")
  @long_name("--width")
  width?: int32;

  @doc("List entries by lines instead of by columns.")
  @short_name("-x")
  across: boolean = false;

  @doc("Sort alphabetically by entry extension.")
  @short_name("-X")
  sort_by_extension: boolean = false;

  @doc("Print any security context of each file.")
  @short_name("-Z")
  @long_name("--context")
  context: boolean = false;

  @doc("End each output line with NUL, not newline.")
  @long_name("--zero")
  zero: boolean = false;

  @doc("List one file per line.")
  @short_name("-1")
  one_per_line: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
  version: boolean = false;

  @doc("The files to list. The current directory is listed when there are none.")
  @effect(Access.READ)
  files: Path[];
}
