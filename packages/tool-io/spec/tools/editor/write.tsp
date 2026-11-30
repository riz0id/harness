import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Write;

@doc("Arguments for one call of the write tool.")
model WriteInput {
  @doc("Path of the file to write. A relative path is resolved against the workspace root.")
  @effect(Access.WRITE)
  path: Path;

  @doc("The full text to write to the file.")
  content: string;
}

@doc("The outcome of a successful write.")
model WriteResult {
  @doc("The path that was written, resolved against the workspace root.")
  path: Path;
}

@error
@doc("The base error class for `write` errors.")
model WriteError {}

@doc("The path is already taken by an entry that is not a regular file, so a file cannot be written there.")
@print("{path} is taken by an entry that is not a regular file")
model PathTakenError extends WriteError {
  @doc("Path of the entry, resolved against the workspace root.")
  path: Path;
}

@doc("A parent of the path is taken by an entry that is not a directory, so a file cannot be written there.")
@print("{path} is not a directory")
model NotADirectory extends WriteError {
  @doc("Path of the entry that is not a directory, resolved against the workspace root.")
  path: Path;
}
