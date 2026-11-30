import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python-cli",
  diagnostics: {
    "required-option": {
      severity: "error",
      messages: {
        default: paramMessage`Option '${"name"}' must be optional, because the flag can be absent.`,
      },
    },
    "missing-implicit": {
      severity: "error",
      messages: {
        default: paramMessage`Option '${"name"}' takes an optional value but has no @implicit value.`,
      },
    },
    "no-spelling": {
      severity: "error",
      messages: {
        default: paramMessage`Option '${"name"}' has no @short or @long spelling.`,
      },
    },
    "duplicate-spelling": {
      severity: "error",
      messages: {
        default: paramMessage`Spelling '${"spelling"}' is declared by more than one option of '${"name"}'.`,
      },
    },
    "unsupported-type": {
      severity: "error",
      messages: {
        default: paramMessage`Type of '${"name"}' cannot be emitted as Python.`,
      },
    },
    "invalid-template": {
      severity: "error",
      messages: {
        default: paramMessage`Token template '${"template"}' cannot be matched.`,
      },
    },
    "no-forms": {
      severity: "error",
      messages: {
        default: paramMessage`Command '${"name"}' declares no @forms.`,
      },
    },
  },
  state: {
    arguments: {
      description: "Arguments of each Cli decorator applied to a type, keyed by decorator name.",
    },
  },
});

export const { reportDiagnostic, stateKeys: StateKeys } = $lib;
