import "typespec-python-models";

using TypeSpecPythonModels;
using Sandbox;

namespace ToolIO.Tools.Search;

@doc("Arguments for one call of the search tool.")
model SearchInput {
  @doc("Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names.")
  @sandboxed
  @file
  glob: Glob;

  @doc("Regular expression matched against each line of each file searched.")
  pattern: string;

  @doc("Whether `pattern` matches letters only in the same case.")
  case_sensitive?: boolean = false;

  @doc("Most matches to return. When absent, every match is returned, however many there are.")
  @minValue(1)
  limit?: int32;
}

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

@doc("A match of `pattern` in a line of a file.")
model SearchMatch {
  @doc("Path of the file, resolved against the workspace root.")
  path: Path;

  @doc("Location of the first character of the match.")
  location: SourceLocation;

  @doc("The text that `pattern` matched, in full, however long it is.")
  text: string;
}

@doc("The matches found by a search.")
model SearchResult {
  @doc("The matches, ordered by path, then by line, then by position in the line.")
  matches: SearchMatch[];

  @doc("Whether more matches exist than were returned, because the search reached `limit`. Always false when no `limit` was given.")
  truncated: boolean;

  @doc("Paths of the files that matched `glob` but were not searched, because the sandbox does not grant read access to them.")
  denied: Path[];
}

@error
@doc("The base error class for `search` errors.")
model SearchError {}

@doc("`pattern` is not a valid regular expression.")
@print("{pattern} is not a valid regular expression")
model InvalidPatternError extends SearchError {
  @doc("The `pattern` the call was made with.")
  pattern: string;
}
