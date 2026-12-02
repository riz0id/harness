import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python",
  diagnostics: {
    "invalid-identifier": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' is not a valid Python identifier.`,
      },
    },
    "missing-python-module": {
      severity: "error",
      messages: { default: paramMessage`No [project] name found for '${"path"}'.` },
    },
    "anonymous-type": {
      severity: "error",
      messages: {
        default: paramMessage`Anonymous type '${"name"}' must be declared with a name.`,
      },
    },
  },
  state: {
    pythonType: {
      description:
        "Dotted path of the Python type a scalar, enum, or message is emitted as.",
    },
    effect: {
      description:
        "Access that an input field needs to the path it names before an operation runs.",
    },
    flag: {
      description: "Enums that are emitted as a Python enum.Flag.",
    },
  },
});

export const { reportDiagnostic } = $lib;
