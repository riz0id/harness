import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

union StatCached {
  "always",
  "never",
  "default",
}

@doc("Display file or file system status, as GNU coreutils `stat` does.")
@command("stat")
model Stat {
  @doc("Follow links.")
  @variant(#{ `true`: #["-L", "--dereference"] })
  dereference: boolean = false;

  @doc("Display file system status instead of file status.")
  @variant(#{ `true`: #["-f", "--file-system"] })
  file_system: boolean = false;

  @doc("Specify how to use cached attributes.")
  @argument("--cached")
  cached?: StatCached;

  @doc("Use this format instead of the default, with a newline after each use.")
  @argument("-c", "--format")
  format?: string;

  @doc("Like `--format`, but interpret backslash escapes and do not output a trailing newline.")
  @argument("--printf")
  printf?: string;

  @doc("Print the information in terse form.")
  @variant(#{ `true`: #["-t", "--terse"] })
  terse: boolean = false;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
  version: boolean = false;

  @doc("The files to display the status of.")
  @effect(Access.READ)
  @minItems(1)
  files: Path[];
}
