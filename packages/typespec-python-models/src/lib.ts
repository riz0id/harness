import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python-models",
  diagnostics: {
    "unsupported-type": {
      severity: "error",
      messages: { default: paramMessage`Type '${"name"}' cannot be emitted as Python.` },
    },
    "anonymous-type": {
      severity: "error",
      messages: { default: paramMessage`Anonymous type '${"name"}' must be declared with a name.` },
    },
    "invalid-identifier": {
      severity: "error",
      messages: { default: paramMessage`'${"name"}' is not a valid Python identifier.` },
    },
    "duplicate-name": {
      severity: "error",
      messages: { default: paramMessage`Python name '${"name"}' is declared more than once.` },
    },
    "duplicate-module": {
      severity: "error",
      messages: { default: paramMessage`Python module '${"name"}' is generated from more than one file.` },
    },
    "unsupported-default": {
      severity: "error",
      messages: { default: paramMessage`Default value of '${"name"}' cannot be emitted as Python.` },
    },
    "invalid-print-template": {
      severity: "error",
      messages: { default: paramMessage`Print template '${"template"}' has an unmatched brace.` },
    },
    "unknown-print-field": {
      severity: "error",
      messages: { default: paramMessage`Print template names unknown field '${"name"}'.` },
    },
    "unsupported-operation": {
      severity: "error",
      messages: {
        default: paramMessage`Operation '${"name"}' must spread one named model and return one non-error type.`,
      },
    },
    "missing-effect": {
      severity: "error",
      messages: { default: paramMessage`Operation '${"name"}' has sandboxed fields but no @effect.` },
    },
    "missing-context": {
      severity: "error",
      messages: { default: paramMessage`Interface '${"name"}' has sandboxed fields but no @withContext.` },
    },
    "file-not-sandboxed": {
      severity: "error",
      messages: { default: paramMessage`Field '${"name"}' is marked @file but not @sandboxed.` },
    },
    "missing-python-module": {
      severity: "error",
      messages: { default: paramMessage`No [tool.uv.build-backend] module-name found for '${"path"}'.` },
    },
    "invalid-python-type": {
      severity: "error",
      messages: { default: paramMessage`Python type '${"name"}' must be a dotted path such as 'module.Name'.` },
    },
  },
  state: {
    print: { description: "Template rendered by the generated __str__ of a model." },
    pythonType: { description: "Dotted path of the Python type a scalar, enum, or message is emitted as." },
    effect: { description: "Effect of a tool operation on its environment." },
    context: { description: "Scalar whose value an interface's generated class is constructed with." },
    sandboxed: { description: "Input fields checked against the context before an operation runs." },
    file: {
      description: "Input fields that name an existing regular file, or a glob matching such files, checked against the context before an operation runs.",
    },
    nonempty: { description: "String and list fields that must not be empty." },
  },
});

export const { reportDiagnostic } = $lib;
