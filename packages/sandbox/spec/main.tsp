import "typespec-python-models";

using TypeSpec.Reflection;
using TypeSpecPythonModels;

namespace Sandbox;

@pythonType("enum.Flag")
enum Flag {}

@doc("The access rights that a sandbox grants for a file path.")
enum Access {
  ...Flag,

  @doc("No permissions are granted for this file path. Being the empty set of rights, it is contained in every other value and contributes nothing when combined with one.")
  NONE: 0,

  @doc("Permission to read the contents of this file path.")
  READ: 1,

  @doc("Permission to modify the contents of this file path. It implies `READ`.")
  WRITE: 3,

  @doc("Permission to execute this file path.")
  EXECUTE: 4,
}

extern dec effect(target: Operation, effect: valueof Access);

@pythonType("pathlib.Path")
scalar Path extends string;

@pythonType("sandbox.Glob")
@doc("A glob pattern over filesystem paths. A pattern with no wildcards names a single path.")
scalar Glob extends string;

@pythonType("builtins.OSError")
@doc("The fields the operating system sets on a failed call.")
model OSErrorFields {
  @doc("The error number.")
  errno: int32;

  @doc("The operating system's description of errno.")
  strerror: string;

  @doc("Path the failed call was given, as the caller gave it.")
  filename: string;

  @doc("The second path of a two-path operation. The sandbox never sets it.")
  filename2?: string;
}

@error
@pythonType("builtins.PermissionError")
@doc("The sandbox does not grant the access a call needs to the path, or the operating system denies it. The error number is errno.EACCES.")
model PermissionError is OSErrorFields;

@error
@pythonType("builtins.FileNotFoundError")
@doc("No regular file exists at the path. The error number is errno.ENOENT.")
model FileNotFoundError is OSErrorFields;
