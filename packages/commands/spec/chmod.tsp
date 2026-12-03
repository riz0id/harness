import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

@doc("Change the mode of files, as GNU coreutils `chmod` does.")
@command("chmod")
model Chmod {
  @doc("Like verbose, but report only when a change is made.")
  @variant(#{ `true`: #["-c", "--changes"] })
  changes: boolean = false;

  @doc("Suppress most error messages.")
  @variant(#{ `true`: #["-f", "--silent", "--quiet"] })
  silent: boolean = false;

  @doc("Output a diagnostic for every file processed.")
  @variant(#{ `true`: #["-v", "--verbose"] })
  verbose: boolean = false;

  @doc("Affect the referent of each symbolic link, or each symbolic link itself when turned off.")
  @variant(#{ `true`: #["--dereference"], `false`: #["-h", "--no-dereference"] })
  dereference?: boolean;

  @doc("Fail to operate recursively on `/`, or do not treat `/` specially when turned off.")
  @variant(#{ `true`: #["--preserve-root"], `false`: #["--no-preserve-root"] })
  preserve_root?: boolean;

  @doc("Use the mode of this file instead of a mode word.")
  @argument("--reference")
  @effect(Access.READ)
  reference?: Path;

  @doc("Change files and directories recursively.")
  @variant(#{ `true`: #["-R", "--recursive"] })
  recursive: boolean = false;

  @doc("If a command line argument is a symbolic link to a directory, traverse it.")
  @variant(#{ `true`: #["-H"] })
  follow_command_line_symlinks: boolean = false;

  @doc("Traverse every symbolic link to a directory encountered, or do not traverse any symbolic links when turned off.")
  @variant(#{ `true`: #["-L"], `false`: #["-P"] })
  follow_symlinks?: boolean;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
  version: boolean = false;

  @doc("The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given.")
  @unless(Chmod.reference)
  mode?: string;

  @doc("The files to change the mode of.")
  @effect(Access.WRITE)
  @minItems(1)
  files: Path[];
}
