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

@doc("A range of text in a text file, from the position of its first character up to the position one past its last character.")
model SourceSpan {
  @doc("Position of the first character in the span.")
  start: SourceLocation;

  @doc("Position one past the last character in the span.")
  end: SourceLocation;
}
