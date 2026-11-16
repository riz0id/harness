import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Read;

@doc("Arguments for one call of the read tool.")
model ReadInput {
  @doc("Path of the file to read. A relative path is resolved against the workspace root.")
  @sandboxed
  @file
  path: Path;

  @doc("Offset into the file to start reading from, in characters, counting from 0. Line terminators count as characters.")
  @minValue(0)
  offset?: int32 = 0;

  @doc("Most characters to return, starting at `offset`. When absent, characters are returned up to the end of the file or the size limit, whichever comes first.")
  @minValue(0)
  limit?: int32;
}

@doc("A range of text read from a text file.")
model ReadResult {
  @doc("The path that was read, resolved against the workspace root.")
  path: Path;

  @doc("The text read, starting at `offset`.")
  content: string;

  @doc("Line number of the first line in `content`, counting from 0.")
  start_line: int32;

  @doc("Line number one past the last line in `content`, counting from 0. Equal to `start_line` when `content` is empty.")
  end_line: int32;

  @doc("Offset into the file one past the last character read, in the same units as `offset`. Pass it as `offset` to continue reading. Equal to `offset` when `content` is empty.")
  end_offset: int32;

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
