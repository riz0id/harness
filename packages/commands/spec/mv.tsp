import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

union MvBackup {
  "none",
  "off",
  "numbered",
  "t",
  "existing",
  "nil",
  "simple",
  "never",
}

union MvUpdate {
  "all",
  "none",
  "none-fail",
  "older",
}

@doc("Rename or move files, as GNU coreutils `mv` does.")
@command("mv")
model Mv {
  @doc("Make a backup of each existing destination file, using this version control method.")
  @long_name("--backup")
  backup_control?: MvBackup;

  @doc("Make a backup of each existing destination file.")
  @short_name("-b")
  backup: boolean = false;

  @doc("Explain how a file is copied. Implies `-v`.")
  @long_name("--debug")
  debug: boolean = false;

  @doc("Exchange source and destination.")
  @long_name("--exchange")
  exchange: boolean = false;

  @doc("Do not prompt before overwriting.")
  @short_name("-f")
  @long_name("--force")
  force: boolean = false;

  @doc("Prompt before overwrite.")
  @short_name("-i")
  @long_name("--interactive")
  interactive: boolean = false;

  @doc("Do not overwrite an existing file.")
  @short_name("-n")
  @long_name("--no-clobber")
  no_clobber: boolean = false;

  @doc("Do not copy if renaming fails.")
  @long_name("--no-copy")
  no_copy: boolean = false;

  @doc("Remove any trailing slashes from each source.")
  @long_name("--strip-trailing-slashes")
  strip_trailing_slashes: boolean = false;

  @doc("Override the usual backup suffix.")
  @short_name("-S")
  @long_name("--suffix")
  suffix?: string;

  @doc("Move all sources into this directory.")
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
  update_mode?: MvUpdate;

  @doc("Equivalent to `--update=older`.")
  @short_name("-u")
  update: boolean = false;

  @doc("Explain what is being done.")
  @short_name("-v")
  @long_name("--verbose")
  verbose: boolean = false;

  @doc("Set the SELinux security context of the destination file to the default type.")
  @short_name("-Z")
  @long_name("--context")
  context: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
  version: boolean = false;

  @doc("The files to move.")
  @effect(Access.WRITE)
  @minItems(1)
  sources: Path[];

  @doc("The name to rename one source to, or the directory to move the sources into. Absent when `-t` is given.")
  @effect(Access.WRITE)
  @unless(Mv.target_directory)
  dest?: Path;
}
