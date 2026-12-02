import "../dist/index.js";

using TypeSpec.Reflection;

namespace TypeSpecPythonCLI;

/**
 * Declare a model as the grammar of a command. Each property of the model is
 * one argument of the command. A property marked with `@long_name`,
 * `@short_name` or `@switch` is a named option, and every other property is a
 * positional operand, matched in declaration order with the properties of a
 * base model first. All names of one option are aliases of one another.
 *
 * A `boolean` option is a flag that takes no value and defaults to false,
 * unless it is marked with `@switch`. Any other option takes one value. An
 * option with an array type may be given more than once.
 *
 * An argument whose type is an enum or a named union of string literals takes
 * exactly one of those words.
 *
 * An argument whose type is an enum marked as a flag, with integer members, takes
 * a comma-separated list of member names written in any case, and its value is the
 * combination of those members.
 *
 * An argument may be omitted if its property is optional or has a default. An
 * array that is given no word is empty, or has no value when its property is
 * optional with no default. The only default an array may declare is the empty
 * array. An array positional takes every remaining operand that later
 * positionals do not need. On the command line, options and positionals may be
 * interleaved, `--` ends the options so that every later word is a positional,
 * and a lone `-` is a positional.
 *
 * @param name The name the command is run by.
 */
extern dec command(target: Model, name: valueof string);

/**
 * Give a property of a command model the long names of a named option.
 *
 * A long name is two dashes and a word, such as `--line-number`. An option
 * that takes a value takes it after `=` or as the next word
 * (`--max-count=5`, `--max-count 5`).
 *
 * @param names The long names of the option, each written as on the command line.
 */
extern dec long_name(target: ModelProperty, ...names: valueof string[]);

/**
 * Give a property of a command model the short names of a named option.
 *
 * A short name is one dash and one character, such as `-n`. Short flags may be
 * clustered, as in `-rf`. An option that takes a value takes it attached or as
 * the next word (`-m5`, `-m 5`).
 *
 * @param names The short names of the option, each written as on the command line.
 */
extern dec short_name(target: ModelProperty, ...names: valueof string[]);

/**
 * Make a boolean property of a command model an option that can be turned on
 * and off.
 *
 * The property must be an optional boolean with no default. Its value is true
 * when one of the `on` names is the last of its names on the command line,
 * false when one of the `off` names is the last, and absent when none of its
 * names is given.
 *
 * @param on The names that turn the option on, each written as a long name or a short name.
 * @param off The names that turn the option off, each written as a long name or a short name.
 */
extern dec switch(target: ModelProperty, on: valueof string[], off: valueof string[]);

/**
 * Make a positional of a command model depend on options of the same model.
 *
 * When none of the options is given on the command line, the positional is
 * required. When any of them is given, the positional takes no word of the
 * command line and has no value. The positional must be an optional property
 * with no default. Each option must be one that may be omitted: optional, with
 * a default, or an array.
 *
 * @param options The options that each replace the positional.
 */
extern dec unless(target: ModelProperty, ...options: ModelProperty[]);
