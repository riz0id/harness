import "typespec-python-models";

using TypeSpecPythonModels;

namespace Sandbox;

@pythonType("pathlib.Path")
scalar Path extends string;

@pythonType("sandbox.Glob")
@doc("A glob pattern over filesystem paths. A pattern with no wildcards names a single path.")
scalar Glob extends string;

@error
@doc("The sandbox does not grant the access a call needs to some paths.")
@print("access to {paths} is denied")
model Denied {
  @doc("The paths that access was denied to, as the caller gave them.")
  @nonempty
  paths: Path[];
}

@error
@pythonType("builtins.FileNotFoundError")
@doc("No regular file exists at the path.")
model FileNotFoundError {
  @doc("The error number, errno.ENOENT.")
  errno: int32;

  @doc("The operating system's description of errno.")
  strerror: string;

  @doc("Path the file was expected at, as the caller gave it.")
  filename: string;

  @doc("The second path of a two-path operation. The sandbox never sets it.")
  filename2?: string;
}
