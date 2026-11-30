import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-tool-schemas",
  diagnostics: {
    "unsupported-type": {
      severity: "error",
      messages: { default: paramMessage`Type '${"name"}' cannot be emitted as a JSON schema.` },
    },
    "anonymous-type": {
      severity: "error",
      messages: { default: paramMessage`Anonymous type '${"name"}' must be declared with a name.` },
    },
    "unsupported-default": {
      severity: "error",
      messages: { default: paramMessage`Default value of '${"name"}' cannot be emitted as JSON.` },
    },
    "unsupported-operation": {
      severity: "error",
      messages: {
        default: paramMessage`Operation '${"name"}' must spread one named model that has no derived models and return one non-error type.`,
      },
    },
    "recursive-model": {
      severity: "error",
      messages: { default: paramMessage`Model '${"name"}' refers to itself, so it cannot be inlined.` },
    },
    "invalid-tool-name": {
      severity: "error",
      messages: {
        default: paramMessage`Operation name '${"name"}' must be 1 to 64 letters, digits, underscores or hyphens.`,
      },
    },
  },
});

export const { reportDiagnostic } = $lib;
