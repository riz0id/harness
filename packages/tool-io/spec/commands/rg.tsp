import "typespec-python-cli";

using Cli;

scalar Engine extends string;
scalar When extends string;
scalar ColorType extends string;
scalar ColorAttribute extends string;

enum ByteSizeSuffix {
  K,
  M,
  G,
}

@doc("Accepts suffixes of K, M or G. If no suffix is provided the input is treated as bytes.")
@token("{n}{suffix}")
model ByteSize {
  @minValue(0)
  n: integer;

  suffix?: ByteSizeSuffix;
}

@token("{attribute}:{value}")
model ColorStyle {
  attribute: ColorAttribute;
  value: string;
}

@doc("The format of the flag is {type}:{attribute}:{value}.")
@token("{type}:{style}")
model ColorSpec {
  type: ColorType;
  style: "none" | ColorStyle;
}

@form
model Search {
  @summary("A regular expression used for searching.")
  @doc("""
    A regular expression used for searching. To match a pattern
    beginning with a dash, use the -e/--regexp flag.
    """)
  pattern: regex;

  @count("*")
  @summary("A file or directory to search.")
  @doc("""
    A file or directory to search. Directories are searched
    recursively. File paths specified on the command line
    override glob and ignore rules.
    """)
  path: path;
}

@form
@requires(InputOptions.regexp)
model SearchByOption {
  @count("*")
  @summary("A file or directory to search.")
  @doc("A file or directory to search.")
  path: path;
}

@section("INPUT OPTIONS")
model InputOptions {
  @short("-e")
  @long("--regexp")
  @count("*")
  @valueName("PATTERN")
  @summary("A pattern to search for.")
  @doc("""
    A pattern to search for. This option can be provided multiple
    times, where all patterns given are searched, in addition to
    any patterns provided by -f/--file.
    """)
  regexp?: regex;

  @short("-z")
  @long("--search-zip")
  @negate("--no-search-zip")
  @summary("Search in compressed files.")
  @doc("Search in compressed files.")
  `search-zip`?: boolean;
}

@section("SEARCH OPTIONS")
model SearchOptions {
  @long("--engine")
  @default("default")
  @overrides(SearchOptions.pcre2, SearchOptions.`auto-hybrid-regex`)
  @summary("Specify which regex engine to use.")
  @doc("Specify which regular expression engine to use.")
  engine?: Engine;

  @long("--no-unicode")
  @negate("--unicode")
  @summary("Disable Unicode mode.")
  @doc("Disable Unicode mode.")
  `no-unicode`?: boolean;

  @short("-P")
  @long("--pcre2")
  @doc("Use PCRE2 for matching.")
  pcre2?: boolean;

  #deprecated "DEPRECATED"
  @long("--auto-hybrid-regex")
  @negate("--no-auto-hybrid-regex")
  @summary("Use PCRE2 if appropriate.")
  @doc("Use PCRE2 if appropriate.")
  `auto-hybrid-regex`?: boolean;
}

@section("FILTER OPTIONS")
model FilterOptions {
  @short("-d")
  @long("--max-depth", "--maxdepth")
  @minValue(0)
  @valueName("NUM")
  @summary("Descend at most NUM directories.")
  @doc("Descend at most NUM directories.")
  `max-depth`?: integer;

  @long("--max-filesize")
  @valueName("NUM")
  @summary("Ignore files larger than NUM in size.")
  @doc("Ignore files larger than NUM in size. This does not apply to directories.")
  `max-filesize`?: ByteSize;

  @short("-u")
  @long("--unrestricted")
  @count(1, 3)
  @levels("--no-ignore", "--no-ignore --hidden", "--no-ignore --hidden --binary")
  @summary("Reduce the level of \"smart\" filtering.")
  @doc("This flag reduces the level of \"smart\" filtering. Repeated uses (up to 3) reduces the filtering even more.")
  unrestricted?: boolean;
}

@section("OUTPUT OPTIONS")
model OutputOptions {
  @long("--color")
  @default("auto")
  @valueName("WHEN")
  @summary("When to use color.")
  @doc("This flag controls when to use colors.")
  color?: When;

  @long("--colors")
  @count("*")
  @valueName("COLOR_SPEC")
  @summary("Configure color settings and styles.")
  @doc("This flag specifies color settings for use in the output.")
  colors?: ColorSpec;
}

@command("rg")
@summary("ripgrep (rg) recursively searches the current directory for lines matching a regex pattern.")
@forms(Search, SearchByOption)
model Rg {
  ...InputOptions;
  ...SearchOptions;
  ...FilterOptions;
  ...OutputOptions;
}
