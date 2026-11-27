namespace ToolIO.Tools;

@doc("A position in a text file.")
model SourceLocation {
  @doc("Line number of the line the position is in, counting from 1.")
  @minValue(1)
  line: int32;

  @doc("Position in the line, counting characters from 0.")
  @minValue(0)
  column: int32;

  @doc("Position in the file, counting characters from 0, including line endings.")
  @minValue(0)
  offset: int32;
}
