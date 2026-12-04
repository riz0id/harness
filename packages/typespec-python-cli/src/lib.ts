import { createTypeSpecLibrary, paramMessage } from "@typespec/compiler";

export const $lib = createTypeSpecLibrary({
  name: "typespec-python-cli",
  diagnostics: {
    "invalid-name": {
      severity: "error",
      messages: {
        default: paramMessage`Command name '${"name"}' must not be empty or hold whitespace or '/'.`,
        argument: paramMessage`Argument name '${"name"}' must be a long name or a short name.`,
        shorthand: paramMessage`Shorthand name '${"name"}' must be a long name or a short name.`,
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
    "invalid-argument": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' is a boolean and cannot be an argument. Declare a flag with '@variant'.`,
      },
    },
    "invalid-shorthand": {
      severity: "error",
      messages: {
        default: paramMessage`Shorthands of '${"name"}' must be a dictionary from a key to a list of names.`,
      },
    },
    "invalid-shorthand-key": {
      severity: "error",
      messages: {
        default: paramMessage`'${"key"}' is not a shorthand key of '${"name"}'. Use 'true' or 'false' for a boolean, or the name of a member of its flag enum.`,
      },
    },
    "invalid-switch": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' must be a boolean that is not an array, with at least one shorthand that turns it on and one that turns it off, to be a switch. A switch is declared '?: boolean' with no default, or ': boolean' with a default.`,
      },
    },
    "invalid-implicit": {
      severity: "error",
      messages: {
        default: paramMessage`'${"name"}' must be an array positional with an @effect, and not an option, to take @implicit.`,
        option: paramMessage`'${"name"}' must be a boolean option of the same command.`,
      },
    },
  },
  state: {
    command: { description: "Name of the command a model is the grammar of." },
    fixed: {
      description:
        "Arguments that every run of a command model passes before the ones its properties give.",
    },
    argument: {
      description:
        "Names of the option that takes a value that a model property declares.",
    },
    shorthand: {
      description:
        "Names that set the option a model property declares to a fixed value.",
    },
    unless: {
      description: "Options that replace the positional a model property declares.",
    },
    implicit: {
      description:
        "Path that an empty array positional stands for, and the options that make it stand for it.",
    },
  },
});

export const { reportDiagnostic } = $lib;
