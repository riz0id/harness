import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Errors;

@error
@doc("No file exists at the path.")
@print("no file exists at {path}")
model FileNotFound {
  @doc("Path the file was expected at, resolved against the workspace root.")
  path: Path;
}

@error
@doc("The path names a directory or another non-file entry.")
@print("{path} is not a regular file")
model NotAFile {
  @doc("Path that is not a regular file, resolved against the workspace root.")
  path: Path;
}

@error
@doc("The file is not valid UTF-8 text.")
@print("{path} is not valid UTF-8 text")
model NotText {
  @doc("Path of the file that is not valid UTF-8 text, resolved against the workspace root.")
  path: Path;
}
