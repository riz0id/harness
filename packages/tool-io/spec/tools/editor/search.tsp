import "typespec-python-models";
import "../source_location.tsp";

using TypeSpecPythonModels;
using Sandbox;
using ToolIO.Tools;

namespace ToolIO.Tools.Search;

@doc("Arguments for one call of the search tool.")
model SearchInput {
  @doc("Glob that the paths of the files to search must match. A relative glob is resolved against the workspace root, and a glob with no wildcards matches only the file it names.")
  @effect(Access.READ)
  glob: Glob;

  @doc("Regular expression matched against each line of each file searched.")
  pattern: string;

  @doc("Whether `pattern` matches letters only in the same case.")
  case_sensitive: boolean = false;

  @doc("Most matches to return, up to a cap of 1000 matches. The default value 0 means the cap, and larger values are reduced to it.")
  @minValue(0)
  limit: int32 = 0;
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

  @doc("Whether more matches exist than were returned, because the search reached `limit` or the cap on matches.")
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
