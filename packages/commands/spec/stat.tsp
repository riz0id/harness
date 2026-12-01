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
  @short_name("-L")
  @long_name("--dereference")
  dereference: boolean = false;

  @doc("Display file system status instead of file status.")
  @short_name("-f")
  @long_name("--file-system")
  file_system: boolean = false;

  @doc("Specify how to use cached attributes.")
  @long_name("--cached")
  cached?: StatCached;

  @doc("Use this format instead of the default, with a newline after each use.")
  @short_name("-c")
  @long_name("--format")
  format?: string;

  @doc("Like `--format`, but interpret backslash escapes and do not output a trailing newline.")
  @long_name("--printf")
  printf?: string;

  @doc("Print the information in terse form.")
  @short_name("-t")
  @long_name("--terse")
  terse: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
  version: boolean = false;

  @doc("The files to display the status of.")
  @effect(Access.READ)
  @minItems(1)
  files: Path[];
}
