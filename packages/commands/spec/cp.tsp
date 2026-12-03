import "typespec-python-cli";
import "typespec-python-models";
import "sandbox";

using TypeSpecPythonCLI;
using TypeSpecPythonModels;
using Sandbox;

namespace Commands;

union CpBackup {
  "none",
  "off",
  "numbered",
  "t",
  "existing",
  "nil",
  "simple",
  "never",
}

@doc("The attributes of a file that `cp` can preserve.")
@flags
enum Attributes {
  @doc("Permissions, including any ACL and xattr permissions.")
  MODE: 1,

  @doc("The user and group.")
  OWNERSHIP: 2,

  @doc("The file timestamps.")
  TIMESTAMPS: 4,

  @doc("Hard links.")
  LINKS: 8,

  @doc("The security context.")
  CONTEXT: 16,

  @doc("Extended attributes.")
  XATTR: 32,

  @doc("All attributes.")
  ALL: 63,

  @doc("Mode, ownership and timestamps. This is what `-p` preserves.")
  DEFAULT: 7,
}

union CpUpdate {
  "all",
  "none",
  "none-fail",
  "older",
}

union CpWhen {
  "always",
  "auto",
  "never",
}

@doc("Copy files and directories, as GNU coreutils `cp` does.")
@command("cp")
model Cp {
  @doc("Same as `-dR --preserve=all`.")
  @variant(#{ `true`: #["-a", "--archive"] })
  archive: boolean = false;

  @doc("Do not copy the file data, just the attributes.")
  @variant(#{ `true`: #["--attributes-only"] })
  attributes_only: boolean = false;

  @doc("Make a backup of each existing destination file, using this version control method.")
  @argument("--backup")
  backup_control?: CpBackup;

  @doc("Make a backup of each existing destination file.")
  @variant(#{ `true`: #["-b"] })
  backup: boolean = false;

  @doc("Copy contents of special files when recursive.")
  @variant(#{ `true`: #["--copy-contents"] })
  copy_contents: boolean = false;

  @doc("Same as `--no-dereference --preserve=links`.")
  @variant(#{ `true`: #["-d"] })
  no_dereference_preserve_links: boolean = false;

  @doc("Explain how a file is copied. Implies `-v`.")
  @variant(#{ `true`: #["--debug"] })
  debug: boolean = false;

  @doc("If an existing destination file cannot be opened, remove it and try again. Ignored when `-n` is also used.")
  @variant(#{ `true`: #["-f", "--force"] })
  force: boolean = false;

  @doc("Prompt before overwrite. Overrides a previous `-n`.")
  @variant(#{ `true`: #["-i", "--interactive"] })
  interactive: boolean = false;

  @doc("Follow command-line symbolic links in the sources.")
  @variant(#{ `true`: #["-H"] })
  dereference_command_line: boolean = false;

  @doc("Always follow symbolic links in the sources, or never follow them when turned off.")
  @variant(#{ `true`: #["-L", "--dereference"], `false`: #["-P", "--no-dereference"] })
  dereference?: boolean;

  @doc("Follow existing symbolic links to directories.")
  @variant(#{ `true`: #["--keep-directory-symlink"] })
  keep_directory_symlink: boolean = false;

  @doc("Hard link files instead of copying.")
  @variant(#{ `true`: #["-l", "--link"] })
  link: boolean = false;

  @doc("Silently skip existing files.")
  @variant(#{ `true`: #["-n", "--no-clobber"] })
  no_clobber: boolean = false;

  @doc("Preserve the attributes in this comma-separated list. `-p` is the same as `--preserve=mode,ownership,timestamps`.")
  @argument("--preserve")
  @variant(#{ DEFAULT: #["-p"] })
  preserve?: Attributes;

  @doc("Do not preserve the attributes in this comma-separated list.")
  @argument("--no-preserve")
  no_preserve?: Attributes;

  @doc("Use the full source file name under the destination directory.")
  @variant(#{ `true`: #["--parents"] })
  parents: boolean = false;

  @doc("Copy directories recursively.")
  @variant(#{ `true`: #["-R", "-r", "--recursive"] })
  recursive: boolean = false;

  @doc("Control clone/copy-on-write copies.")
  @argument("--reflink")
  reflink?: CpWhen;

  @doc("Remove each existing destination file before attempting to open it.")
  @variant(#{ `true`: #["--remove-destination"] })
  remove_destination: boolean = false;

  @doc("Control creation of sparse files.")
  @argument("--sparse")
  sparse?: CpWhen;

  @doc("Remove any trailing slashes from each source.")
  @variant(#{ `true`: #["--strip-trailing-slashes"] })
  strip_trailing_slashes: boolean = false;

  @doc("Make symbolic links instead of copying.")
  @variant(#{ `true`: #["-s", "--symbolic-link"] })
  symbolic_link: boolean = false;

  @doc("Override the usual backup suffix.")
  @argument("-S", "--suffix")
  suffix?: string;

  @doc("Copy all sources into this directory.")
  @argument("-t", "--target-directory")
  @effect(Access.WRITE)
  target_directory?: Path;

  @doc("Treat the destination as a normal file.")
  @variant(#{ `true`: #["-T", "--no-target-directory"] })
  no_target_directory: boolean = false;

  @doc("Control which existing files are updated.")
  @argument("--update")
  update_mode?: CpUpdate;

  @doc("Equivalent to `--update=older`.")
  @variant(#{ `true`: #["-u"] })
  update: boolean = false;

  @doc("Explain what is being done.")
  @variant(#{ `true`: #["-v", "--verbose"] })
  verbose: boolean = false;

  @doc("Stay on this file system.")
  @variant(#{ `true`: #["-x", "--one-file-system"] })
  one_file_system: boolean = false;

  @doc("Set the SELinux security context of the destination file to the default type.")
  @variant(#{ `true`: #["-Z"] })
  context: boolean = false;

  @doc("Set the SELinux or SMACK security context of the destination file to this value.")
  @argument("--context")
  security_context?: string;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
  version: boolean = false;

  @doc("The files to copy.")
  @effect(Access.READ)
  @minItems(1)
  sources: Path[];

  @doc("The file to copy one source to, or the directory to copy the sources into. Absent when `-t` is given.")
  @effect(Access.WRITE)
  @unless(Cp.target_directory)
  dest?: Path;
}
