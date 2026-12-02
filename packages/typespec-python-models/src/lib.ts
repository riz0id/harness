import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python-models",
  diagnostics: {
    "unsupported-type": {
      severity: "error",
      messages: {
        default: paramMessage`Type '${"name"}' cannot be emitted as Python.`,
        schema: paramMessage`Type '${"name"}' cannot be emitted as a JSON schema.`,
        parse: paramMessage`Type '${"name"}' cannot be parsed from a tool input.`,
      },
    },
    "missing-parse-error": {
      severity: "error",
      messages: {
        default: paramMessage`Operation '${"name"}' needs a model marked @parseError to parse its input.`,
      },
    },
    "invalid-parse-error": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' must be an @error model with string properties 'field' and 'expected' to be a parse error.`,
        duplicate: paramMessage`'${"name"}' is a second @parseError model; only one is allowed.`,
      },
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
    "missing-python-module": {
      severity: "error",
      messages: { default: paramMessage`No [project] name found for '${"path"}'.` },
    },
    "invalid-python-type": {
      severity: "error",
      messages: { default: paramMessage`Python type '${"name"}' must be a dotted path such as 'module.Name'.` },
    },
    "recursive-model": {
      severity: "error",
      messages: { default: paramMessage`Model '${"name"}' refers to itself, so its JSON schema cannot be inlined.` },
    },
  },
  state: {
    print: { description: "Template rendered by the generated __str__ of a model." },
    pythonType: { description: "Dotted path of the Python type a scalar, enum, or message is emitted as." },
    effect: { description: "Access that an input field needs to the path it names before an operation runs." },
    parseError: { description: "The error model that generated parsers raise for an invalid input." },
  },
});

export const { reportDiagnostic } = $lib;
