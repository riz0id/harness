import "../dist/src/index.js";

using TypeSpec.Reflection;

namespace TypeSpecPythonModels;

extern dec print(target: Model, template: valueof string);

extern dec pythonType(target: Scalar | Enum | Model, name: valueof string);

enum Effect {
  NONE,
  READ,
  WRITE,
  EXECUTE,
}

extern dec effect(target: Operation, effect: valueof Effect);

extern dec withContext(target: Interface, type: Scalar);

extern dec sandboxed(target: ModelProperty);

extern dec file(target: ModelProperty);

extern dec nonempty(target: ModelProperty);
