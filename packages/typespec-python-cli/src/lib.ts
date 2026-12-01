import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python-cli",
  diagnostics: {
    "invalid-name": {
      severity: "error",
      messages: {
        default: paramMessage`Command name '${"name"}' must not be empty or hold whitespace or '/'.`,
        long: paramMessage`Long name '${"name"}' must be two dashes and a word.`,
        short: paramMessage`Short name '${"name"}' must be one dash and one character.`,
        missing: "At least one name must be given.",
      },
    },
    "duplicate-name": {
      severity: "error",
      messages: {
        default: paramMessage`Command '${"name"}' is declared more than once.`,
        option: paramMessage`Option name '${"name"}' is declared more than once in this command.`,
      },
    },
    "unsupported-type": {
      severity: "error",
      messages: {
        default: paramMessage`Type '${"type"}' of '${"name"}' cannot be a command line argument.`,
        positional: paramMessage`Positional '${"name"}' cannot be a boolean.`,
        repeated: paramMessage`Option '${"name"}' cannot be an array of booleans.`,
      },
    },
    "flag-default": {
      severity: "error",
      messages: { default: paramMessage`Boolean option '${"name"}' must default to false.` },
    },
    "ambiguous-positionals": {
      severity: "error",
      messages: {
        default: paramMessage`Positional '${"name"}' is the second array positional of its command.`,
        optional: paramMessage`Optional positional '${"name"}' cannot be followed by a required positional or combined with an array positional.`,
      },
    },
    "invalid-unless": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' must be an optional positional with no default and not an array to depend on an option.`,
        option: paramMessage`'${"name"}' must be an optional option of the same command with no default and not an array.`,
      },
    },
  },
  state: {
    command: { description: "Name of the command a model is the grammar of." },
    longName: { description: "Long names of the option a model property declares." },
    shortName: { description: "Short names of the option a model property declares." },
    unless: { description: "Option that replaces the positional a model property declares." },
  },
});

export const { reportDiagnostic } = $lib;
