import "../dist/src/index.js";
import "typespec-access";

using TypeSpec.Reflection;
using TypeSpecAccess;

namespace TypeSpecPythonModels;

extern dec print(target: Model, template: valueof string);

extern dec pythonType(target: Scalar | Enum | Model, name: valueof string);

extern dec effect(target: Operation, effect: valueof Access);

extern dec withContext(target: Interface, type: Scalar);

extern dec sandboxed(target: ModelProperty);

extern dec file(target: ModelProperty);

extern dec nonempty(target: ModelProperty);
