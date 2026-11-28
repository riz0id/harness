import "typespec-python-models";
import "typespec-access";
import "sandbox";
import "./tools/editor/read.tsp";
import "./tools/editor/update.tsp";
import "./tools/editor/write.tsp";
import "./tools/editor/search.tsp";
import "./tools/editor.tsp";
import "./tools/terminal/run.tsp";
import "./tools/terminal.tsp";

using TypeSpecPythonModels;
using TypeSpecAccess;

namespace ToolIO;

@@pythonType(Access, "sandbox.Access");

@pythonType("sandbox.Sandbox")
scalar Sandbox;
