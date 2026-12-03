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
  @argument("--backup")
  backup_control?: MvBackup;

  @doc("Make a backup of each existing destination file.")
  @variant(#{ `true`: #["-b"] })
  backup: boolean = false;

  @doc("Explain how a file is copied. Implies `-v`.")
  @variant(#{ `true`: #["--debug"] })
  debug: boolean = false;

  @doc("Exchange source and destination.")
  @variant(#{ `true`: #["--exchange"] })
  exchange: boolean = false;

  @doc("Do not prompt before overwriting.")
  @variant(#{ `true`: #["-f", "--force"] })
  force: boolean = false;

  @doc("Prompt before overwrite.")
  @variant(#{ `true`: #["-i", "--interactive"] })
  interactive: boolean = false;

  @doc("Do not overwrite an existing file.")
  @variant(#{ `true`: #["-n", "--no-clobber"] })
  no_clobber: boolean = false;

  @doc("Do not copy if renaming fails.")
  @variant(#{ `true`: #["--no-copy"] })
  no_copy: boolean = false;

  @doc("Remove any trailing slashes from each source.")
  @variant(#{ `true`: #["--strip-trailing-slashes"] })
  strip_trailing_slashes: boolean = false;

  @doc("Override the usual backup suffix.")
  @argument("-S", "--suffix")
  suffix?: string;

  @doc("Move all sources into this directory.")
  @argument("-t", "--target-directory")
  @effect(Access.WRITE)
  target_directory?: Path;

  @doc("Treat the destination as a normal file.")
  @variant(#{ `true`: #["-T", "--no-target-directory"] })
  no_target_directory: boolean = false;

  @doc("Control which existing files are updated.")
  @argument("--update")
  update_mode?: MvUpdate;

  @doc("Equivalent to `--update=older`.")
  @variant(#{ `true`: #["-u"] })
  update: boolean = false;

  @doc("Explain what is being done.")
  @variant(#{ `true`: #["-v", "--verbose"] })
  verbose: boolean = false;

  @doc("Set the SELinux security context of the destination file to the default type.")
  @variant(#{ `true`: #["-Z", "--context"] })
  context: boolean = false;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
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
