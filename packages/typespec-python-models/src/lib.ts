import { createTypeSpecLibrary, paramMessage, type JSONSchemaType } from "@typespec/compiler";

export interface PythonModelsOptions {
  "output-file"?: string;
}

const options: JSONSchemaType<PythonModelsOptions> = {
  type: "object",
  additionalProperties: false,
  properties: {
    "output-file": { type: "string", nullable: true },
  },
};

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
    "invalid-python-type": {
      severity: "error",
      messages: { default: paramMessage`Python type '${"name"}' must be a dotted path such as 'module.Name'.` },
    },
  },
  state: {
    print: { description: "Template rendered by the generated __str__ of a model." },
    pythonType: { description: "Dotted path of the Python type a scalar is emitted as." },
  },
  emitter: { options },
});

export const { reportDiagnostic } = $lib;
