import "typespec-python-models";
import "./terminal/run.tsp";

using TypeSpecPythonModels;
using Sandbox;
using ToolIO.Tools.Run;

namespace ToolIO.Tools.Terminal;

@doc("Runs shell source in the workspace.")
interface Terminal {
  @doc("Run shell source to completion and return the status of its last pipeline and its output.")
  run(...RunInput): RunResult | FileNotFoundError | PermissionError | RunError;
}
