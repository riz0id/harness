# CLI declarations in TypeSpec

A translation of the declarations in [cli-lang.md](cli-lang.md) from the Racket declaration language into TypeSpec, written against a hypothetical TypeSpec library named `Cli`.

The translation is 1-to-1 in this sense: a CLI specification can be converted from Racket to TypeSpec and from TypeSpec to Racket without losing any part of the specification.

This is a design sketch. The `Cli` library does not exist yet and none of the code below has been compiled.

## Declarations

As in `cli-lang.md`, `mv` and the module it shares with `cp` are complete, and one param of each distinct shape is shown for `cp`, `find` and `rg`.

### Shared by `cp` and `mv`

```typespec
import "@llm-harness/typespec-cli";

using Cli;

namespace Coreutils;

@doc("The version control method may be selected via the --backup option or through the VERSION_CONTROL environment variable.")
enum Backup {
  @aliases("off")
  @doc("never make backups (even if --backup is given)")
  none,

  @aliases("t")
  @doc("make numbered backups")
  numbered,

  @aliases("nil")
  @doc("numbered if numbered backups exist, simple otherwise")
  existing,

  @aliases("never")
  @doc("always make simple backups")
  simple,
}

@doc("UPDATE controls which existing files in the destination are replaced.")
enum Update {
  @doc("the default operation when an --update option is not specified, and results in all existing files in the destination being replaced.")
  all,

  @doc("like the --no-clobber option, in that no files in the destination are replaced, and skipped files do not induce a failure.")
  none,

  @doc("also ensures no files are replaced in the destination, but any skipped files are diagnosed and induce a failure.")
  `none-fail`,

  @doc("the default operation when --update is specified, and results in files being replaced if they're older than the corresponding source file.")
  older,
}

@form
model Rename {
  @doc("File to copy or move.")
  source: path;

  @doc("Destination name.")
  dest: path;
}

@form
model MoveInto {
  @count("+")
  @doc("Files to copy or move.")
  source: path;

  @kind("dir")
  @doc("Directory to put them in.")
  directory: path;
}

@form
@requires(TargetParams.`target-directory`)
model MoveIntoTarget {
  @count("+")
  @doc("Files to copy or move.")
  source: path;
}

union TransferForms {
  Rename,
  MoveInto,
  MoveIntoTarget,
}

model BackupParams {
  @long("--backup")
  @value("optional")
  @valueName("CONTROL")
  @doc("make a backup of each existing destination file")
  backup?: Backup;

  @short("-b")
  @doc("like --backup but does not accept an argument")
  `backup-simple`?: boolean;

  @short("-S")
  @long("--suffix")
  @valueName("SUFFIX")
  @default("~")
  @doc("override the usual backup suffix")
  suffix?: string;
}

model UpdateParams {
  @long("--update")
  @value("optional")
  @implicit("older")
  @default("all")
  @doc("control which existing files are updated")
  update?: Update;

  @short("-u")
  @expands("--update=older")
  @doc("equivalent to --update[=older].")
  `update-older`?: boolean;
}

model TargetParams {
  @short("-t")
  @long("--target-directory")
  @kind("dir")
  @valueName("DIRECTORY")
  @doc("all SOURCE arguments go into DIRECTORY")
  `target-directory`?: path;

  @short("-T")
  @long("--no-target-directory")
  @doc("treat DEST as a normal file")
  `no-target-directory`?: boolean;
}

model CommonParams {
  @long("--debug")
  @expands("-v")
  @doc("explain how a file is copied.  Implies -v")
  debug?: boolean;

  @long("--strip-trailing-slashes")
  @doc("remove any trailing slashes from each SOURCE argument")
  `strip-trailing-slashes`?: boolean;

  @short("-v")
  @long("--verbose")
  @doc("explain what is being done")
  verbose?: boolean;

  @long("--help")
  @doc("display this help and exit")
  help?: boolean;

  @long("--version")
  @doc("output version information and exit")
  version?: boolean;
}
```

### `mv`

```typespec
import "@llm-harness/typespec-cli";
import "./coreutils.tsp";

using Cli;
using Coreutils;

@exclusive("overwrite")
model Overwrite {
  @short("-f")
  @long("--force")
  @doc("do not prompt before overwriting")
  force?: boolean;

  @short("-i")
  @long("--interactive")
  @doc("prompt before overwrite")
  interactive?: boolean;

  @short("-n")
  @long("--no-clobber")
  @doc("do not overwrite an existing file")
  `no-clobber`?: boolean;
}

@command("mv")
@summary("Rename SOURCE to DEST, or move SOURCE(s) to DIRECTORY.")
@forms(TransferForms)
@note("If you specify more than one of -i, -f, -n, only the final one takes effect.")
model Mv {
  ...BackupParams;
  ...UpdateParams;
  ...TargetParams;
  ...CommonParams;

  @long("--exchange")
  @doc("exchange source and destination")
  exchange?: boolean;

  ...Overwrite;

  @long("--no-copy")
  @doc("do not copy if renaming fails")
  `no-copy`?: boolean;

  @short("-Z")
  @long("--context")
  @doc("set SELinux security context of destination file to default type")
  context?: boolean;
}
```

### `cp`: the shapes `mv` does not have

`Attribute` and `Reflink` are undeclared here, as they are in the Racket.

```typespec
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
```

### `find`: one of each shape

`FileType`, `DebugOption` and `FindFormat` are undeclared, as in the Racket.

```typespec
enum Sign {
  @doc("greater than")
  plus: "+",

  @doc("less than")
  minus: "-",
}

@doc("+n for greater than n, -n for less than n, n for exactly n.")
@token("{op}{n}")
model Numeric {
  op?: Sign;

  @minValue(0)
  n: integer;
}

union Exec {
  @listClose(";")
  each: string[],

  @listClose("{}", "+")
  batch: string[],
}

@tuple
model Fprintf {
  file: path;
  format: FindFormat;
}

enum ExprOperator {
  @word("-a", "-and")
  @implied
  @doc("expr2 is not evaluated if expr1 is false.")
  and,

  @word("-o", "-or")
  @doc("Or; expr2 is not evaluated if expr1 is true.")
  or,

  @word(",")
  @doc("List; both expr1 and expr2 are always evaluated.")
  list,
}

@section("Operators")
model Operators<T> {
  @word("(")
  @close(")")
  @doc("Force precedence.")
  paren?: T;

  @word("!", "-not")
  @doc("True if expr is false.")
  not?: T;
}

@section("Tests")
model NumericTests<T> {
  @word("-amin")
  @doc("File was last accessed less than, more than or exactly n minutes ago.")
  amin?: T;

  @word("-mtime")
  @doc("File's data was last modified less than, more than or exactly n*24 hours ago.")
  mtime?: T;
}

@section("Tests")
model Tests {
  @word("-name")
  @doc("Base of file name matches shell pattern pattern.")
  name?: glob;

  @word("-empty")
  @doc("File is empty and is either a regular file or a directory.")
  empty?: boolean;

  @word("-type")
  @separator(",")
  @doc("File is of type c.")
  type?: FileType[];

  @word("-newer{X}{Y}")
  @vars(#{ X: #["a", "B", "c", "m"], Y: #["a", "B", "c", "m"] })
  @doc("Succeeds if timestamp X of the file being considered is newer than timestamp Y of the file reference.")
  `newer-xy`?: path;
}

@section("Global options")
model GlobalOptions {
  @word("-maxdepth")
  @minValue(0)
  @doc("Descend at most levels levels of directories below the starting-points.")
  maxdepth?: integer;

  @word("-files0-from")
  @stdin("-")
  @conflicts(FindOperands.`starting-point`)
  @doc("Read the starting points from file instead of getting them on the command line.")
  `files0-from`?: path;
}

@section("Actions")
model Actions {
  @word("-print")
  @doc("True; print the full file name on the standard output, followed by a newline.")
  print?: boolean;

  @word("-exec")
  @doc("Execute command; true if 0 status is returned.")
  exec?: Exec;

  @word("-fprintf")
  @doc("True; like -printf but write to file like -fprint.")
  fprintf?: Fprintf;
}

@operators(ExprOperator)
model Expr {
  ...Operators<Expr>;
  ...NumericTests<Numeric>;
  ...Tests;
  ...GlobalOptions;
  ...Actions;
}

@exclusive("symlinks")
model Symlinks {
  @short("-P")
  @doc("Never follow symbolic links.  This is the default behaviour.")
  `never-follow`?: boolean;

  @short("-L")
  @doc("Follow symbolic links.")
  follow?: boolean;

  @short("-H")
  @doc("Do not follow symbolic links, except while processing the command line arguments.")
  `follow-cmdline`?: boolean;
}

@form
model FindOperands {
  @count("*")
  @default(".")
  @doc("Root of a directory tree to search.")
  `starting-point`: path;

  @default("-print")
  @doc("What to match and what to do with each match.")
  expression?: Expr;
}

@command("find")
@summary("search for files in a directory hierarchy")
@order("strict")
@forms(FindOperands)
model Find {
  ...Symlinks;

  @short("-D")
  @separator(",")
  @doc("Print diagnostic information.")
  debug?: DebugOption[];

  @short("-O")
  @minValue(0)
  @maxValue(3)
  @attach("adjacent")
  @doc("Enables query optimisation.")
  optimise?: integer;
}
```

### `rg`: one of each shape

`Engine`, `When`, `ColorType`, `ColorAttribute` and the `pcre2` param are undeclared, as in the Racket.

```typespec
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
  regexp: regex;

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
  unrestricted: boolean;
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
  colors: ColorSpec;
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
```

## Generated names

These names exist only on the TypeSpec side and are dropped going back to Racket:

- **Forms:** `Rename`, `MoveInto`, `MoveIntoTarget`, `FindOperands`, `Search`, `SearchByOption`.
- **`defaults` blocks:** `Overwrite`, `Symlinks`, `Operators`, `NumericTests`, `Tests`, `GlobalOptions`, `Actions`, and the four `rg` option models.
- **Inline types:** `Fprintf`, `ByteSizeSuffix`, `ColorStyle`, and the `style` part of `ColorSpec`.
- **Members and variants:** `plus`, `minus`, `each`, `batch`, `and`, `or`, `list`, and the enum name `ExprOperator`.

## Unverified

- That `@section` and `@exclusive` on a spread model, including a templated one, can be recovered from the spread properties.
- That `Expr` can spread `Operators<Expr>` while it is still being declared.
- That `@overrides` can reference a sibling property, and that the `Expr` → `GlobalOptions` → `FindOperands` → `Expr` cycle resolves.
- That `` TargetParams.`target-directory` `` is valid member-reference syntax with a backticked name.
- That triple-quoted strings strip indentation the way `@text{...}` does.
