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

  @doc("Line number to start reading from, counting from 0.")
  @minValue(0)
  offset?: int32 = 0;

  @doc("Most lines to return, starting at `offset`. When absent, lines are returned up to the end of the file or the size limit, whichever comes first.")
  @minValue(0)
  limit?: int32;
}

@doc("A range of lines read from a text file.")
model ReadResult {
  @doc("The path that was read, resolved against the workspace root.")
  path: Path;

  @doc("The lines read, joined with newlines. Lines longer than the line limit are cut short.")
  content: string;

  @doc("Line number of the first line in `content`, counting from 0. Equal to `offset`.")
  start_line: int32;

  @doc("Line number one past the last line in `content`, counting from 0. Pass it as `offset` to continue reading. Equal to `start_line` when `content` is empty.")
  end_line: int32;

  @doc("Number of lines read, which are the lines in `content`.")
  total_lines: int32;

  @doc("Whether `content` stopped short of the requested range because it reached the size limit, or because a line was cut.")
  truncated: boolean;
}

@error
@doc("The base error class for `read` errors.")
model ReadError {}

@doc("`offset` is greater than `total_lines`.")
@print("offset {offset} is past the end of the file, which has {total_lines} lines")
model OffsetOutOfRange extends ReadError {
  @doc("The `offset` the call was made with.")
  offset: int32;

  @doc("Number of lines in the whole file.")
  total_lines: int32;
}
