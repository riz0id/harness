import "typespec-python-cli";

using Cli;

scalar Attribute extends string;
scalar Reflink extends string;

model Cp {
  @short("-a")
  @long("--archive")
  @expands("-dR --preserve=all")
  @doc("same as -dR --preserve=all")
  archive?: boolean;

  @short("-R", "-r")
  @long("--recursive")
  @doc("copy directories recursively")
  recursive?: boolean;

  @long("--preserve")
  @separator(",")
  @value("optional")
  @valueName("ATTR_LIST")
  @implicit("mode,ownership,timestamps")
  @doc("preserve the specified attributes")
  preserve?: Attribute[];

  @long("--reflink")
  @value("optional")
  @implicit("always")
  @default("auto")
  @valueName("WHEN")
  @doc("control clone/CoW copies.")
  reflink?: Reflink;

  #deprecated "See also --update"
  @short("-n")
  @long("--no-clobber")
  @doc("silently skip existing files.")
  `no-clobber`?: boolean;
}
