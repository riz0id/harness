import "typespec-python-models";
import "../errors.tsp";
import "./editor/read.tsp";
import "./editor/update.tsp";
import "./editor/write.tsp";
import "./editor/search.tsp";

using TypeSpecPythonModels;
using Sandbox;
using ToolIO.Errors;
using ToolIO.Tools.Read;
using ToolIO.Tools.Update;
using ToolIO.Tools.Write;
using ToolIO.Tools.Search;

namespace ToolIO.Tools.TextEditor;

@withContext(ToolIO.Sandbox)
@doc("Reads, searches, writes, and replaces text in text files in the workspace.")
interface Editor {
  @doc("Read a range of text from a text file in the workspace.")
  @effect(Access.READ)
  read(...ReadInput): ReadResult | OSError | NotText | OffsetOutOfRange;

  @doc("Replace exact text in a text file in the workspace.")
  @effect(Access.WRITE)
  update(...UpdateInput): UpdateResult | OSError | NotText | NoChange | SpanOutOfRange;

  @doc("Create a text file, or replace all of the text in one, in the workspace.")
  @effect(Access.WRITE)
  write(...WriteInput): WriteResult | PathTakenError | NotADirectory | OSError;

  @doc("Search the files in the workspace whose paths match a glob for the lines that match a regular expression.")
  @effect(Access.READ)
  search(...SearchInput): SearchResult | OSError | InvalidPatternError;
}
