import "typespec-python-models";
import "../source_location.tsp";

using TypeSpecPythonModels;
using Sandbox;
using ToolIO.Tools;

namespace ToolIO.Tools.Read;

@doc("Arguments for one call of the read tool.")
model ReadInput {
  @doc("Path of the file to read. A relative path is resolved against the workspace root.")
  @sandboxed
  @file
  path: Path;

  @doc("Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters.")
  @minValue(0)
  offset: int32 = 0;

  @doc("Most characters to return, starting at `offset`, up to a cap of 262144 characters. The default value 0 means the cap, and larger values are reduced to it.")
  @minValue(0)
  limit: int32 = 0;
}

@doc("A range of text read from a text file.")
model ReadResult {
  @doc("The path that was read, resolved against the workspace root.")
  path: Path;

  @doc("The text read, starting at `offset`.")
  content: string;

  @doc("Position of the first character in `content`.")
  start: SourceLocation;

  @doc("Position one past the last character in `content`, which is where a read continues from. Equal to `start` when `content` is empty.")
  end: SourceLocation;

  @doc("Whether `content` stopped short of the requested range because it reached the size limit.")
  truncated: boolean;
}

@error
@doc("The base error class for `read` errors.")
model ReadError {}

@doc("`offset` is greater than `file_size`.")
@print("offset {offset} is past the end of the file, which has {file_size} characters")
model OffsetOutOfRange extends ReadError {
  @doc("The `offset` the call was made with.")
  offset: int32;

  @doc("The size of the file in the same units the offset is reported in.")
  file_size: int32;
}
