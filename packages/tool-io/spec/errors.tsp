import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Errors;

@error
@parseError
@doc("The input of a tool call does not match the input the tool declares.")
@print("{field} must be {expected}")
model InvalidInput {
  @doc("Name of the input field that is invalid. A field of a nested value is written as a dotted path.")
  field: string;

  @doc("What the field must be for the input to be valid.")
  expected: string;
}

@error
@doc("The file is not valid UTF-8 text.")
@print("{path} is not valid UTF-8 text")
model NotText {
  @doc("Path of the file that is not valid UTF-8 text, resolved against the workspace root.")
  path: Path;
}

@error
@doc("A position in the file is past the end of the file, so it does not lie within the file.")
@print("offset {offset} is past the end of the file, which has {file_size} characters")
model OutOfRangeError {
  @doc("The offset that is past the end of the file. For `update`, it is the offset that `span` ends at.")
  offset: int32;

  @doc("The size of the file in the same units the offset is reported in.")
  file_size: int32;
}
