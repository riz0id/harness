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
  @effect(Effect.READ)
  read(...ReadInput): ReadResult | FileNotFoundError | NotText | PermissionError | OffsetOutOfRange;

  @doc("Replace exact text in a text file in the workspace.")
  @effect(Effect.WRITE)
  update(...UpdateInput): UpdateResult | FileNotFoundError | NotText | NoChange | PermissionError;

  @doc("Create a text file, or replace all of the text in one, in the workspace.")
  @effect(Effect.WRITE)
  write(...WriteInput): WriteResult | PathTakenError | NotADirectory | PermissionError | FileNotFoundError;

  @doc("Search the files in the workspace whose paths match a glob for the lines that match a regular expression.")
  @effect(Effect.READ)
  search(...SearchInput): SearchResult | PermissionError | InvalidPatternError | FileNotFoundError;
}
