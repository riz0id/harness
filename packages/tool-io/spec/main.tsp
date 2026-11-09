import "typespec-python-models";
import "sandbox";
import "./tools/read.tsp";

using TypeSpecPythonModels;

namespace ToolIO;

@@pythonType(Effect, "sandbox.Access");

@pythonType("sandbox.Sandbox")
scalar Sandbox;
