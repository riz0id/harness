import "typespec-python-models";

using TypeSpecPythonModels;

namespace ToolIO.Tools.Read;

@pythonType("pathlib.Path")
scalar Path extends string;

@doc("Arguments for one call of the read tool.")
model ReadInput {
  @doc("Path of the file to read. A relative path is resolved against the workspace root.")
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
  @doc("The path that was read, resolved to an absolute path.")
  path: Path;

  @doc("The lines read, joined with newlines. Lines longer than the line limit are cut short.")
  content: string;

  @doc("Line number of the first line in `content`, counting from 0. Equal to `offset`.")
  start_line: int32;

  @doc("Line number one past the last line in `content`, counting from 0. Pass it as `offset` to continue reading. Equal to `start_line` when `content` is empty.")
  end_line: int32;

  @doc("Number of lines in the whole file.")
  total_lines: int32;

  @doc("Whether `content` stopped short of the requested range because it reached the size limit, or because a line was cut.")
  truncated: boolean;
}

@error
@doc("The base error class for `read` errors.")
model ReadError {}

@doc("The base class for `read` errors that concern a particular file.")
model ReadFileError extends ReadError {
  path: Path;
}

@doc("No file exists at the path.")
@print("no file exists at {path}")
model FileNotFound extends ReadFileError {}

@doc("The path names a directory or another non-file entry.")
@print("{path} is not a regular file")
model NotAFile extends ReadFileError {}

@doc("The file is not valid UTF-8 text.")
@print("{path} is not valid UTF-8 text")
model NotText extends ReadFileError {}

@doc("The sandbox does not grant read access to the path, or the path escapes the workspace root.")
@print("read access to {path} is denied")
model ReadDenied extends ReadFileError {}

@doc("`offset` is greater than `total_lines`.")
@print("offset {offset} is past the end of the file, which has {total_lines} lines")
model OffsetOutOfRange extends ReadError {
  offset: int32;
  total_lines: int32;
}

@doc("Read a range of lines from a text file in the workspace.")
@effect(Effect.READ)
op read(...ReadInput): ReadResult | FileNotFound | NotAFile | NotText | ReadDenied | OffsetOutOfRange;
