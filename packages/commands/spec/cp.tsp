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
  @short_name("-a")
  @long_name("--archive")
  archive: boolean = false;

  @doc("Do not copy the file data, just the attributes.")
  @long_name("--attributes-only")
  attributes_only: boolean = false;

  @doc("Make a backup of each existing destination file, using this version control method.")
  @long_name("--backup")
  backup_control?: CpBackup;

  @doc("Make a backup of each existing destination file.")
  @short_name("-b")
  backup: boolean = false;

  @doc("Copy contents of special files when recursive.")
  @long_name("--copy-contents")
  copy_contents: boolean = false;

  @doc("Same as `--no-dereference --preserve=links`.")
  @short_name("-d")
  no_dereference_preserve_links: boolean = false;

  @doc("Explain how a file is copied. Implies `-v`.")
  @long_name("--debug")
  debug: boolean = false;

  @doc("If an existing destination file cannot be opened, remove it and try again. Ignored when `-n` is also used.")
  @short_name("-f")
  @long_name("--force")
  force: boolean = false;

  @doc("Prompt before overwrite. Overrides a previous `-n`.")
  @short_name("-i")
  @long_name("--interactive")
  interactive: boolean = false;

  @doc("Follow command-line symbolic links in the sources.")
  @short_name("-H")
  dereference_command_line: boolean = false;

  @doc("Always follow symbolic links in the sources, or never follow them when turned off.")
  @switch(#["-L", "--dereference"], #["-P", "--no-dereference"])
  dereference?: boolean;

  @doc("Follow existing symbolic links to directories.")
  @long_name("--keep-directory-symlink")
  keep_directory_symlink: boolean = false;

  @doc("Hard link files instead of copying.")
  @short_name("-l")
  @long_name("--link")
  link: boolean = false;

  @doc("Silently skip existing files.")
  @short_name("-n")
  @long_name("--no-clobber")
  no_clobber: boolean = false;

  @doc("Same as `--preserve=mode,ownership,timestamps`.")
  @short_name("-p")
  preserve: boolean = false;

  @doc("Preserve the attributes in this comma-separated list.")
  @long_name("--preserve")
  preserve_attributes?: Attributes;

  @doc("Do not preserve the attributes in this comma-separated list.")
  @long_name("--no-preserve")
  no_preserve?: Attributes;

  @doc("Use the full source file name under the destination directory.")
  @long_name("--parents")
  parents: boolean = false;

  @doc("Copy directories recursively.")
  @short_name("-R", "-r")
  @long_name("--recursive")
  recursive: boolean = false;

  @doc("Control clone/copy-on-write copies.")
  @long_name("--reflink")
  reflink?: CpWhen;

  @doc("Remove each existing destination file before attempting to open it.")
  @long_name("--remove-destination")
  remove_destination: boolean = false;

  @doc("Control creation of sparse files.")
  @long_name("--sparse")
  sparse?: CpWhen;

  @doc("Remove any trailing slashes from each source.")
  @long_name("--strip-trailing-slashes")
  strip_trailing_slashes: boolean = false;

  @doc("Make symbolic links instead of copying.")
  @short_name("-s")
  @long_name("--symbolic-link")
  symbolic_link: boolean = false;

  @doc("Override the usual backup suffix.")
  @short_name("-S")
  @long_name("--suffix")
  suffix?: string;

  @doc("Copy all sources into this directory.")
  @short_name("-t")
  @long_name("--target-directory")
  @effect(Access.WRITE)
  target_directory?: Path;

  @doc("Treat the destination as a normal file.")
  @short_name("-T")
  @long_name("--no-target-directory")
  no_target_directory: boolean = false;

  @doc("Control which existing files are updated.")
  @long_name("--update")
  update_mode?: CpUpdate;

  @doc("Equivalent to `--update=older`.")
  @short_name("-u")
  update: boolean = false;

  @doc("Explain what is being done.")
  @short_name("-v")
  @long_name("--verbose")
  verbose: boolean = false;

  @doc("Stay on this file system.")
  @short_name("-x")
  @long_name("--one-file-system")
  one_file_system: boolean = false;

  @doc("Set the SELinux security context of the destination file to the default type.")
  @short_name("-Z")
  context: boolean = false;

  @doc("Set the SELinux or SMACK security context of the destination file to this value.")
  @long_name("--context")
  security_context?: string;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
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
