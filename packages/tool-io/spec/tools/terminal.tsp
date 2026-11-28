import "typespec-python-models";
import "typespec-access";
import "./terminal/run.tsp";

using TypeSpecPythonModels;
using TypeSpecAccess;
using Sandbox;
using ToolIO.Tools.Run;

namespace ToolIO.Tools.Terminal;

@withContext(ToolIO.Sandbox)
@doc("Runs programs in the workspace.")
interface Terminal {
  @doc("Run a program to completion and return its exit status and output.")
  @effect(Access.EXECUTE)
  run(...RunInput): RunResult | FileNotFoundError | PermissionError | NotExecutable;
}
