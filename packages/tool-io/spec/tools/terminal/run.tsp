import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Run;

@doc("Arguments for one call of the run tool.")
model RunInput {
  @doc("Path of the program to run. A relative path is resolved against the workspace root, and is not looked up on the search path.")
  @effect(Access.EXECUTE)
  program: Path;

  @doc("The arguments passed to the program, in order, not including the program itself. Each is passed as written, with no shell expansion.")
  args: string[];
}

@doc("The outcome of a program that ran to completion.")
model RunResult {
  @doc("The path that was run, resolved against the workspace root.")
  program: Path;

  @doc("Exit status of the program. A negative value -N means the program was ended by signal N.")
  exit_code: int32;

  @doc("The text the program wrote to standard output, in full, however long it is.")
  stdout: string;

  @doc("The text the program wrote to standard error, in full, however long it is.")
  stderr: string;
}

@error
@doc("The base error class for `run` errors.")
model RunError {}

@doc("The file is not in a format the operating system can execute.")
@print("{path} is not an executable program")
model NotExecutable extends RunError {
  @doc("Path of the file, resolved against the workspace root.")
  path: Path;
}
