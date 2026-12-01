import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

@doc("Change the mode of files, as GNU coreutils `chmod` does.")
@command("chmod")
model Chmod {
  @doc("Like verbose, but report only when a change is made.")
  @short_name("-c")
  @long_name("--changes")
  changes: boolean = false;

  @doc("Suppress most error messages.")
  @short_name("-f")
  @long_name("--silent", "--quiet")
  silent: boolean = false;

  @doc("Output a diagnostic for every file processed.")
  @short_name("-v")
  @long_name("--verbose")
  verbose: boolean = false;

  @doc("Affect the referent of each symbolic link, rather than the symbolic link itself.")
  @long_name("--dereference")
  dereference: boolean = false;

  @doc("Affect each symbolic link, rather than the referent.")
  @short_name("-h")
  @long_name("--no-dereference")
  no_dereference: boolean = false;

  @doc("Do not treat `/` specially.")
  @long_name("--no-preserve-root")
  no_preserve_root: boolean = false;

  @doc("Fail to operate recursively on `/`.")
  @long_name("--preserve-root")
  preserve_root: boolean = false;

  @doc("Use the mode of this file instead of a mode word.")
  @long_name("--reference")
  @effect(Access.READ)
  reference?: Path;

  @doc("Change files and directories recursively.")
  @short_name("-R")
  @long_name("--recursive")
  recursive: boolean = false;

  @doc("If a command line argument is a symbolic link to a directory, traverse it.")
  @short_name("-H")
  follow_command_line_symlinks: boolean = false;

  @doc("Traverse every symbolic link to a directory encountered.")
  @short_name("-L")
  follow_symlinks: boolean = false;

  @doc("Do not traverse any symbolic links.")
  @short_name("-P")
  no_follow_symlinks: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
  version: boolean = false;

  @doc("The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given.")
  @unless(Chmod.reference)
  mode?: string;

  @doc("The files to change the mode of.")
  @effect(Access.WRITE)
  @minItems(1)
  files: Path[];
}
