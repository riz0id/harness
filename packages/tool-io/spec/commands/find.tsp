import "typespec-python-cli";

using Cli;

scalar FindFormat extends string;
scalar FileType extends string;
scalar DebugOption extends string;

enum Sign {
  @doc("greater than")
  plus: "+",

  @doc("less than")
  minus: "-",
}

@doc("+n for greater than n, -n for less than n, n for exactly n.")
@token("{op}{n}")
model Numeric {
  `op`?: Sign;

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
