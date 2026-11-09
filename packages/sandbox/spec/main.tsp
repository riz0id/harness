import "typespec-python-models";

using TypeSpecPythonModels;

namespace Sandbox;

@pythonType("pathlib.Path")
scalar Path extends string;

@error
@doc("The sandbox does not grant the access a call needs to a path, or the path escapes the workspace root.")
@print("access to {path} is denied")
model Denied {
  @doc("The path that access was denied to.")
  path: Path;
}
