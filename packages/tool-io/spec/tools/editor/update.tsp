import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Update;

@doc("Arguments for one call of the update tool.")
model UpdateInput {
  @doc("Path of the file to update. A relative path is resolved against the workspace root. The file is read and rewritten in full, however large it is.")
  @sandboxed
  @file
  path: Path;

  @doc("The exact text to replace, matched character for character, including whitespace and indentation.")
  @nonempty
  old_string: string;

  @doc("The text to put in place of `old_string`. Must differ from `old_string`.")
  new_string: string;
}

@doc("The outcome of a successful update.")
model UpdateResult {
  @doc("The path that was updated, resolved against the workspace root. The file is left unchanged when `replacements` is 0.")
  path: Path;

  @doc("Number of occurrences of `old_string` that were replaced.")
  replacements: int32;
}

@error
@doc("The base error class for `update` errors.")
model UpdateError {}

@doc("`old_string` and `new_string` are the same, so the update would change nothing.")
@print("old_string and new_string are both {text}")
model NoChange extends UpdateError {
  @doc("The text that `old_string` and `new_string` were both given.")
  text: string;
}
