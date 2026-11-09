import "../dist/src/index.js";

using TypeSpec.Reflection;

namespace TypeSpecPythonModels;

extern dec print(target: Model, template: valueof string);

extern dec pythonType(target: Scalar, name: valueof string);

enum Effect {
  NONE,
  READ,
  WRITE,
  EXECUTE,
}

extern dec effect(target: Operation, effect: valueof Effect);
