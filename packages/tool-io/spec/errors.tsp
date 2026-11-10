import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Errors;

@error
@doc("The file is not valid UTF-8 text.")
@print("{path} is not valid UTF-8 text")
model NotText {
  @doc("Path of the file that is not valid UTF-8 text, resolved against the workspace root.")
  path: Path;
}
