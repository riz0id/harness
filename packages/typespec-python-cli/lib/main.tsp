import "../dist/index.js";

using TypeSpec.Reflection;

namespace TypeSpecPythonCLI;

/**
 * Declare a model as the grammar of a command. Each property of the model is
 * one argument of the command. A property marked with `@argument` or a boolean
 * `@variant` is a named option, and every other property is a
 * positional operand, matched in declaration order with the properties of a
 * base model first. All names of one option are aliases of one another.
 *
 * A `boolean` option is declared with `@variant`. A flag has only the key
 * `true`, takes no value and defaults to false. A switch also has the key
 * `false`. Any other option takes one value. Short flags may be clustered,
 * as in `-rf`. An option with an array type may be given more than once.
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
 * @param arguments Words that every run passes before the ones the properties
 * give, such as `--no-config`. Each is written as on the command line.
 */
extern dec command(target: Model, name: valueof string, ...arguments: valueof string[]);

/**
 * Make a property of a command model a named option that takes a value. The
 * property must not be a `boolean`; a flag is declared with `@variant`.
 *
 * A name is a long name, two dashes and a word such as `--max-count`, or a
 * short name, one dash and one character such as `-m`. All names of one option
 * are aliases of one another. A long name takes its value after `=` or as the
 * next word (`--max-count=5`, `--max-count 5`). A short name takes its value
 * attached or as the next word (`-m5`, `-m 5`).
 *
 * @param names The names of the option, each written as on the command line.
 */
extern dec argument(target: ModelProperty, ...names: valueof string[]);

/**
 * Give a property of a command model shorthands. A shorthand is a long name
 * or a short name that takes no value and sets the property to a fixed value.
 * The argument is a dictionary from each value to the names that set it.
 *
 * A `boolean` property uses the keys `true` and `false`, written with
 * backticks:
 *
 * ```tsp
 * @variant(#{ `true`: #["-n", "--line-number"] })
 * line_number: boolean = false;
 * ```
 *
 * A flag has only the key `true`, and it must be declared `: boolean = false`.
 *
 * A switch has both keys. It is `?: boolean` with no default, in which case it
 * is absent when none of its names is given, or `: boolean` with a default of
 * `true` or `false`. Its value is true when one of the `true` names is the last
 * of its names on the command line, and false when one of the `false` names is
 * the last.
 *
 * A property whose type is a flag enum uses the names of its members as keys:
 *
 * ```tsp
 * @variant(#{ DEFAULT: #["-p"] })
 * preserve?: Attributes;
 * ```
 *
 * When the option of the property and a shorthand are both given, the property
 * holds the combination of their members.
 *
 * @param shorthands The names that set each value, each written as on the command line.
 */
extern dec variant(target: ModelProperty, shorthands: valueof unknown);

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

/**
 * Make an array positional of a command model stand for a path when it is given
 * no words. The path is checked as the operands of the array are, and the
 * property must have an `@effect`.
 *
 * With no options, the path stands for the array whenever it is empty. With
 * options, it stands for the array only when one of them is given.
 *
 * @param path The path that stands for the array when it is empty.
 * @param options The boolean options that make the path stand for the array.
 */
extern dec implicit(target: ModelProperty, path: valueof string, ...options: ModelProperty[]);
