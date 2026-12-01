import "typespec-python-cli";
import "sandbox";

using TypeSpecPythonCLI;
using Sandbox;

namespace Commands;

@doc("Concatenate files to standard output, as GNU coreutils `cat` does.")
@command("cat")
model Cat {
  @doc("Equivalent to `-vET`.")
  @short_name("-A")
  @long_name("--show-all")
  show_all: boolean = false;

  @doc("Number nonempty output lines. Overrides `-n`.")
  @short_name("-b")
  @long_name("--number-nonblank")
  number_nonblank: boolean = false;

  @doc("Equivalent to `-vE`.")
  @short_name("-e")
  show_nonprinting_ends: boolean = false;

  @doc("Display `$` at the end of each line.")
  @short_name("-E")
  @long_name("--show-ends")
  show_ends: boolean = false;

  @doc("Number all output lines.")
  @short_name("-n")
  @long_name("--number")
  number: boolean = false;

  @doc("Suppress repeated empty output lines.")
  @short_name("-s")
  @long_name("--squeeze-blank")
  squeeze_blank: boolean = false;

  @doc("Equivalent to `-vT`.")
  @short_name("-t")
  show_nonprinting_tabs: boolean = false;

  @doc("Display tab characters as `^I`.")
  @short_name("-T")
  @long_name("--show-tabs")
  show_tabs: boolean = false;

  @doc("Ignored.")
  @short_name("-u")
  unbuffered: boolean = false;

  @doc("Use `^` and `M-` notation, except for line feeds and tabs.")
  @short_name("-v")
  @long_name("--show-nonprinting")
  show_nonprinting: boolean = false;

  @doc("Display help and exit.")
  @long_name("--help")
  help: boolean = false;

  @doc("Output version information and exit.")
  @long_name("--version")
  version: boolean = false;

  @doc("The files to concatenate, in order. Standard input is read when there are none, and wherever a file is `-`.")
  @effect(Access.READ)
  files: Path[];
}
