import "typespec-python-models";
import "../errors.tsp";
import "./read.tsp";
import "./update.tsp";
import "./write.tsp";

using TypeSpecPythonModels;
using Sandbox;
using ToolIO.Errors;
using ToolIO.Tools.Read;
using ToolIO.Tools.Update;
using ToolIO.Tools.Write;

namespace ToolIO.Tools.TextEditor;

@withContext(ToolIO.Sandbox)
@doc("Reads and replaces text in text files in the workspace.")
interface Editor {
  @doc("Read a range of lines from a text file in the workspace.")
  @effect(Effect.READ)
  read(...ReadInput): ReadResult | FileNotFound | NotAFile | NotText | Denied | OffsetOutOfRange;

  @doc("Replace exact text in a text file in the workspace.")
  @effect(Effect.WRITE)
  update(...UpdateInput): UpdateResult | FileNotFound | NotAFile | NotText | NoChange | Denied;

  @doc("Create a text file, or replace all of the text in one, in the workspace.")
  @effect(Effect.WRITE)
  write(...WriteInput): WriteResult | PathTakenError | Denied;
}
