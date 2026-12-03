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
  @variant(#{ `true`: #["-a", "--all"] })
  all: boolean = false;

  @doc("Do not list implied `.` and `..`.")
  @variant(#{ `true`: #["-A", "--almost-all"] })
  almost_all: boolean = false;

  @doc("With `-l`, print the author of each file.")
  @variant(#{ `true`: #["--author"] })
  author: boolean = false;

  @doc("Print C-style escapes for nongraphic characters.")
  @variant(#{ `true`: #["-b", "--escape"] })
  escape: boolean = false;

  @doc("With `-l`, scale sizes by this size when printing them.")
  @argument("--block-size")
  block_size?: string;

  @doc("Do not list implied entries ending with `~`.")
  @variant(#{ `true`: #["-B", "--ignore-backups"] })
  ignore_backups: boolean = false;

  @doc("Sort by, or show, the time of last change of file status information.")
  @variant(#{ `true`: #["-c"] })
  change_time: boolean = false;

  @doc("List entries by columns.")
  @variant(#{ `true`: #["-C"] })
  columns: boolean = false;

  @doc("Color the output when this condition holds.")
  @argument("--color")
  color?: LsWhen;

  @doc("List directories themselves, not their contents.")
  @variant(#{ `true`: #["-d", "--directory"] })
  directory: boolean = false;

  @doc("Generate output designed for Emacs' dired mode.")
  @variant(#{ `true`: #["-D", "--dired"] })
  dired: boolean = false;

  @doc("Same as `-a -U`.")
  @variant(#{ `true`: #["-f"] })
  unsorted_all: boolean = false;

  @doc("Append an indicator (one of `*/=>@|`) to entries.")
  @variant(#{ `true`: #["-F"] })
  classify: boolean = false;

  @doc("Append an indicator (one of `*/=>@|`) to entries when this condition holds.")
  @argument("--classify")
  classify_when?: LsWhen;

  @doc("Like `--classify`, except do not append `*`.")
  @variant(#{ `true`: #["--file-type"] })
  file_type: boolean = false;

  @doc("Print across (`-x`), with commas (`-m`), horizontal (`-x`), long (`-l`), single-column (`-1`), verbose (`-l`) or vertical (`-C`).")
  @argument("--format")
  format?: LsFormat;

  @doc("Like `-l --time-style=full-iso`.")
  @variant(#{ `true`: #["--full-time"] })
  full_time: boolean = false;

  @doc("Like `-l`, but do not list the owner.")
  @variant(#{ `true`: #["-g"] })
  long_without_owner: boolean = false;

  @doc("Group directories before files.")
  @variant(#{ `true`: #["--group-directories-first"] })
  group_directories_first: boolean = false;

  @doc("In a long listing, do not print group names.")
  @variant(#{ `true`: #["-G", "--no-group"] })
  no_group: boolean = false;

  @doc("With `-l` and `-s`, print sizes like 1K 234M 2G.")
  @variant(#{ `true`: #["-h", "--human-readable"] })
  human_readable: boolean = false;

  @doc("Like `--human-readable`, but use powers of 1000, not 1024.")
  @variant(#{ `true`: #["--si"] })
  si: boolean = false;

  @doc("Follow symbolic links listed on the command line.")
  @variant(#{ `true`: #["-H", "--dereference-command-line"] })
  dereference_command_line: boolean = false;

  @doc("Follow each command line symbolic link that points to a directory.")
  @variant(#{ `true`: #["--dereference-command-line-symlink-to-dir"] })
  dereference_command_line_symlink_to_dir: boolean = false;

  @doc("Do not list implied entries matching this shell pattern. Overridden by `-a` or `-A`.")
  @argument("--hide")
  hide: string[];

  @doc("Hyperlink file names when this condition holds.")
  @argument("--hyperlink")
  hyperlink?: LsWhen;

  @doc("Append an indicator with this style to entry names: none, slash (`-p`), file-type (`--file-type`) or classify (`-F`).")
  @argument("--indicator-style")
  indicator_style?: LsIndicatorStyle;

  @doc("Print the index number of each file.")
  @variant(#{ `true`: #["-i", "--inode"] })
  inode: boolean = false;

  @doc("Do not list implied entries matching this shell pattern.")
  @argument("-I", "--ignore")
  ignore: string[];

  @doc("Default to 1024-byte blocks for file system usage.")
  @variant(#{ `true`: #["-k", "--kibibytes"] })
  kibibytes: boolean = false;

  @doc("Use a long listing format.")
  @variant(#{ `true`: #["-l"] })
  long: boolean = false;

  @doc("When showing file information for a symbolic link, show information for the file the link references.")
  @variant(#{ `true`: #["-L", "--dereference"] })
  dereference: boolean = false;

  @doc("Fill width with a comma-separated list of entries.")
  @variant(#{ `true`: #["-m"] })
  commas: boolean = false;

  @doc("Like `-l`, but list numeric user and group IDs.")
  @variant(#{ `true`: #["-n", "--numeric-uid-gid"] })
  numeric_uid_gid: boolean = false;

  @doc("Print entry names without quoting.")
  @variant(#{ `true`: #["-N", "--literal"] })
  literal: boolean = false;

  @doc("Like `-l`, but do not list group information.")
  @variant(#{ `true`: #["-o"] })
  long_without_group: boolean = false;

  @doc("Append `/` to directories.")
  @variant(#{ `true`: #["-p"] })
  indicator_slash: boolean = false;

  @doc("Print `?` instead of nongraphic characters.")
  @variant(#{ `true`: #["-q", "--hide-control-chars"] })
  hide_control_chars: boolean = false;

  @doc("Show nongraphic characters as-is.")
  @variant(#{ `true`: #["--show-control-chars"] })
  show_control_chars: boolean = false;

  @doc("Enclose entry names in double quotes.")
  @variant(#{ `true`: #["-Q", "--quote-name"] })
  quote_name: boolean = false;

  @doc("Use this quoting style for entry names.")
  @argument("--quoting-style")
  quoting_style?: LsQuotingStyle;

  @doc("Reverse order while sorting.")
  @variant(#{ `true`: #["-r", "--reverse"] })
  reverse: boolean = false;

  @doc("List subdirectories recursively.")
  @variant(#{ `true`: #["-R", "--recursive"] })
  recursive: boolean = false;

  @doc("Print the allocated size of each file, in blocks.")
  @variant(#{ `true`: #["-s", "--size"] })
  size: boolean = false;

  @doc("Sort by file size, largest first.")
  @variant(#{ `true`: #["-S"] })
  sort_by_size: boolean = false;

  @doc("Sort by this word instead of name: none (`-U`), size (`-S`), time (`-t`), version (`-v`), extension (`-X`), name or width.")
  @argument("--sort")
  sort?: LsSort;

  @doc("Select which timestamp is used to display or sort.")
  @argument("--time")
  time?: LsTime;

  @doc("The time and date format with `-l`.")
  @argument("--time-style")
  time_style?: string;

  @doc("Sort by time, newest first.")
  @variant(#{ `true`: #["-t"] })
  sort_by_time: boolean = false;

  @doc("Assume tab stops at each of this many columns instead of 8.")
  @argument("-T", "--tabsize")
  tabsize?: int32;

  @doc("Sort by, or show, access time.")
  @variant(#{ `true`: #["-u"] })
  access_time: boolean = false;

  @doc("Do not sort directory entries.")
  @variant(#{ `true`: #["-U"] })
  unsorted: boolean = false;

  @doc("Natural sort of version numbers within text.")
  @variant(#{ `true`: #["-v"] })
  sort_by_version: boolean = false;

  @doc("Set the output width to this many columns. 0 means no limit.")
  @argument("-w", "--width")
  width?: int32;

  @doc("List entries by lines instead of by columns.")
  @variant(#{ `true`: #["-x"] })
  across: boolean = false;

  @doc("Sort alphabetically by entry extension.")
  @variant(#{ `true`: #["-X"] })
  sort_by_extension: boolean = false;

  @doc("Print any security context of each file.")
  @variant(#{ `true`: #["-Z", "--context"] })
  context: boolean = false;

  @doc("End each output line with NUL, not newline.")
  @variant(#{ `true`: #["--zero"] })
  zero: boolean = false;

  @doc("List one file per line.")
  @variant(#{ `true`: #["-1"] })
  one_per_line: boolean = false;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
  version: boolean = false;

  @doc("The files to list. The current directory is listed when there are none.")
  @effect(Access.READ)
  files: Path[];
}
