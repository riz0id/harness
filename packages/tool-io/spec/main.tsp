import "typespec-python-models";
import "sandbox";
import "./tools/read.tsp";
import "./tools/update.tsp";
import "./tools/write.tsp";
import "./tools/search.tsp";
import "./tools/editor.tsp";

using TypeSpecPythonModels;

namespace ToolIO;

@@pythonType(Effect, "sandbox.Access");

@pythonType("sandbox.Sandbox")
scalar Sandbox;
