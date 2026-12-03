import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

@doc("Concatenate files to standard output, as GNU coreutils `cat` does.")
@command("cat")
model Cat {
  @doc("Equivalent to `-vET`.")
  @variant(#{ `true`: #["-A", "--show-all"] })
  show_all: boolean = false;

  @doc("Number nonempty output lines. Overrides `-n`.")
  @variant(#{ `true`: #["-b", "--number-nonblank"] })
  number_nonblank: boolean = false;

  @doc("Equivalent to `-vE`.")
  @variant(#{ `true`: #["-e"] })
  show_nonprinting_ends: boolean = false;

  @doc("Display `$` at the end of each line.")
  @variant(#{ `true`: #["-E", "--show-ends"] })
  show_ends: boolean = false;

  @doc("Number all output lines.")
  @variant(#{ `true`: #["-n", "--number"] })
  number: boolean = false;

  @doc("Suppress repeated empty output lines.")
  @variant(#{ `true`: #["-s", "--squeeze-blank"] })
  squeeze_blank: boolean = false;

  @doc("Equivalent to `-vT`.")
  @variant(#{ `true`: #["-t"] })
  show_nonprinting_tabs: boolean = false;

  @doc("Display tab characters as `^I`.")
  @variant(#{ `true`: #["-T", "--show-tabs"] })
  show_tabs: boolean = false;

  @doc("Ignored.")
  @variant(#{ `true`: #["-u"] })
  unbuffered: boolean = false;

  @doc("Use `^` and `M-` notation, except for line feeds and tabs.")
  @variant(#{ `true`: #["-v", "--show-nonprinting"] })
  show_nonprinting: boolean = false;

  @doc("Display help and exit.")
  @variant(#{ `true`: #["--help"] })
  help: boolean = false;

  @doc("Output version information and exit.")
  @variant(#{ `true`: #["--version"] })
  version: boolean = false;

  @doc("The files to concatenate, in order. Standard input is read when there are none, and wherever a file is `-`.")
  @effect(Access.READ)
  files: Path[];
}
