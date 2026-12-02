import "../dist/index.js";

using TypeSpec.Reflection;

namespace TypeSpecPythonModels;

extern dec print(target: Model, template: valueof string);

extern dec pythonType(target: Scalar | Enum | Model, name: valueof string);

extern dec flags(target: Enum);

extern dec parseError(target: Model);
