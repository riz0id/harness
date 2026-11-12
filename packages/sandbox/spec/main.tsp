import "typespec-python-models";

using TypeSpecPythonModels;

namespace Sandbox;

@pythonType("pathlib.Path")
scalar Path extends string;

@pythonType("sandbox.Glob")
@doc("A glob pattern over paths in the workspace. A pattern with no wildcards names a single path.")
scalar Glob extends string;

@error
@doc("The sandbox does not grant the access a call needs to some paths, or a path escapes the workspace root.")
@print("access to {paths} is denied")
model Denied {
  @doc("The paths that access was denied to.")
  @nonempty
  paths: Path[];
}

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
