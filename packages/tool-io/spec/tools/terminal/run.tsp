import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Run;

@doc("Arguments for one call of the run tool.")
model RunInput {
  @doc("The shell source to run.")
  source: string;

  @doc("Most seconds the whole source may run for before it is stopped. 120 when omitted.")
  @minValue(1)
  timeout: int32 = 120;
}

@doc("The outcome of shell source that ran to completion.")
model RunResult {
  @doc("Exit status of the last pipeline run. A negative value -N means the program was ended by signal N.")
  exit_code: int32;

  @doc("The text the source wrote to standard output, in full, however long it is.")
  stdout: string;

  @doc("The text the source wrote to standard error, in full, however long it is.")
  stderr: string;
}

@error
@doc("The base error class for `run` errors.")
model RunError {}

@doc("The source did not finish within the timeout, and was stopped.")
@print("the source did not finish within {timeout} seconds")
model TimedOut extends RunError {
  @doc("The timeout that elapsed, in seconds.")
  timeout: int32;

  @doc("The text the source wrote to standard output before it was stopped.")
  stdout: string;

  @doc("The text the source wrote to standard error before it was stopped.")
  stderr: string;
}

@doc("The source is not valid in the supported shell language, or could not be run.")
@print("{message}")
model ShellError extends RunError {
  @doc("A description of what is wrong.")
  message: string;
}
