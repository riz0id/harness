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
        switch: paramMessage`Switch name '${"name"}' must be a long name or a short name.`,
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
      messages: {
        default: paramMessage`Boolean option '${"name"}' must default to false.`,
      },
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
        default: paramMessage`'${"name"}' must be an optional positional with no default and not an array to depend on options.`,
        option: paramMessage`'${"name"}' must be an option of the same command that may be omitted.`,
      },
    },
    "invalid-switch": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' must be an optional boolean with no default and not an array to be a switch.`,
      },
    },
  },
  state: {
    command: { description: "Name of the command a model is the grammar of." },
    longName: { description: "Long names of the option a model property declares." },
    shortName: { description: "Short names of the option a model property declares." },
    switch: {
      description: "Names that turn the option a model property declares on and off.",
    },
    unless: {
      description: "Options that replace the positional a model property declares.",
    },
  },
});

export const { reportDiagnostic } = $lib;
