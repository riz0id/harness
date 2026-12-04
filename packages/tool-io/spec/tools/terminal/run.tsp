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

  @doc("The text the source wrote to standard output, up to the first 262144 characters of it.")
  stdout: string;

  @doc("Whether the text the source wrote to standard output was cut short to fit in `stdout`.")
  stdout_truncated: boolean;

  @doc("The text the source wrote to standard error, up to the first 262144 characters of it.")
  stderr: string;

  @doc("Whether the text the source wrote to standard error was cut short to fit in `stderr`.")
  stderr_truncated: boolean;
}

@error
@doc("The base error class for `run` errors.")
model RunError {}

@doc("The source did not finish within the timeout, and was stopped.")
@print("the source did not finish within {timeout} seconds")
model TimedOut extends RunError {
  @doc("The timeout that elapsed, in seconds.")
  timeout: int32;

  @doc("The text the source wrote to standard output before it was stopped, up to the first 262144 characters of it.")
  stdout: string;

  @doc("Whether the text the source wrote to standard output was cut short to fit in `stdout`.")
  stdout_truncated: boolean;

  @doc("The text the source wrote to standard error before it was stopped, up to the first 262144 characters of it.")
  stderr: string;

  @doc("Whether the text the source wrote to standard error was cut short to fit in `stderr`.")
  stderr_truncated: boolean;
}

@doc("The source is not valid in the supported shell language, or could not be run.")
@print("{message}")
model ShellError extends RunError {
  @doc("A description of what is wrong.")
  message: string;
}
