import type {
  DecoratorContext,
  EnumMember,
  Model,
  ModelProperty,
  Program,
} from "@typespec/compiler";
import { $lib, reportDiagnostic } from "./lib.js";

const COMMAND_NAME = /^[^\s/]+$/;

const LONG_NAME = /^--[^\s=-][^\s=]*$/;

const SHORT_NAME = /^-[^\s-]$/;

const OPTION_NAME = new RegExp(`${LONG_NAME.source}|${SHORT_NAME.source}`);

const LONG_PREFIX = "--";

export type Shorthands = Record<string, string[]>;

export interface Switch {
  on: string[];
  off: string[];
}

export interface FlagShorthand {
  names: string[];
  value: EnumMember;
}

export interface Implicit {
  path: string;
  options: ModelProperty[];
}

export const $decorators = {
  TypeSpecPythonCLI: {
    command: $command,
    argument: $argument,
    variant: $variant,
    unless: $unless,
    implicit: $implicit,
  },
};

export function $command(
  context: DecoratorContext,
  target: Model,
  name: string,
  ...fixed: string[]
): void {
  if (!COMMAND_NAME.test(name)) {
    reportDiagnostic(context.program, {
      code: "invalid-name",
      format: { name },
      target: context.getArgumentTarget(0) ?? context.decoratorTarget,
    });
  }
  fixed.forEach((word, index) => {
    if (!OPTION_NAME.test(word)) {
      reportDiagnostic(context.program, {
        code: "invalid-name",
        messageId: "argument",
        format: { name: word },
        target: context.getArgumentTarget(index + 1) ?? context.decoratorTarget,
      });
    }
  });
  context.program.stateMap($lib.stateKeys.command).set(target, name);
  context.program.stateMap($lib.stateKeys.fixed).set(target, fixed);
}

export function getCommand(program: Program, model: Model): string | undefined {
  return program.stateMap($lib.stateKeys.command).get(model);
}

export function getFixed(program: Program, model: Model): string[] {
  return program.stateMap($lib.stateKeys.fixed).get(model) ?? [];
}

export function $argument(
  context: DecoratorContext,
  target: ModelProperty,
  ...names: string[]
): void {
  checkNames(context, names, OPTION_NAME, "argument");
  context.program.stateMap($lib.stateKeys.argument).set(target, names);
}

export function getArgument(
  program: Program,
  property: ModelProperty,
): string[] | undefined {
  return program.stateMap($lib.stateKeys.argument).get(property);
}

export function $variant(
  context: DecoratorContext,
  target: ModelProperty,
  shorthands: unknown,
): void {
  if (!isShorthands(shorthands)) {
    reportDiagnostic(context.program, {
      code: "invalid-shorthand",
      format: { name: target.name },
      target: context.getArgumentTarget(0) ?? context.decoratorTarget,
    });
    return;
  }
  for (const names of Object.values(shorthands)) {
    checkNames(context, names, OPTION_NAME, "shorthand", 0);
  }
  context.program.stateMap($lib.stateKeys.shorthand).set(target, shorthands);
}

function isShorthands(value: unknown): value is Shorthands {
  return (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value) &&
    Object.values(value).every(
      (names) =>
        Array.isArray(names) && names.every((name) => typeof name === "string"),
    )
  );
}

function checkNames(
  context: DecoratorContext,
  names: string[],
  pattern: RegExp,
  messageId: "argument" | "shorthand",
  argument?: number,
): void {
  if (names.length === 0) {
    reportDiagnostic(context.program, {
      code: "invalid-name",
      messageId: "missing",
      target: context.decoratorTarget,
    });
  }
  names.forEach((name, index) => {
    if (!pattern.test(name)) {
      reportDiagnostic(context.program, {
        code: "invalid-name",
        messageId,
        format: { name },
        target: context.getArgumentTarget(argument ?? index) ?? context.decoratorTarget,
      });
    }
  });
}

export function getLongNames(
  program: Program,
  property: ModelProperty,
): string[] | undefined {
  return namesOf(program, property, true);
}

export function getShortNames(
  program: Program,
  property: ModelProperty,
): string[] | undefined {
  return namesOf(program, property, false);
}

function namesOf(
  program: Program,
  property: ModelProperty,
  long: boolean,
): string[] | undefined {
  const names = [
    ...(getArgument(program, property) ?? []),
    ...(getSwitch(program, property)?.on ?? []),
  ].filter((name) => name.startsWith(LONG_PREFIX) === long);
  return names.length ? names : undefined;
}

export function getShorthands(program: Program, property: ModelProperty): Shorthands {
  return program.stateMap($lib.stateKeys.shorthand).get(property) ?? {};
}

export function getFlagShorthands(
  program: Program,
  property: ModelProperty,
): FlagShorthand[] {
  const type = property.type;
  if (type.kind !== "Enum") return [];
  return Object.entries(getShorthands(program, property)).flatMap(([key, names]) => {
    const member = type.members.get(key);
    return member === undefined ? [] : [{ names, value: member }];
  });
}

export function getSwitch(
  program: Program,
  property: ModelProperty,
): Switch | undefined {
  const { true: on = [], false: off = [] } = getShorthands(program, property);
  return on.length === 0 && off.length === 0 ? undefined : { on, off };
}

export function $unless(
  context: DecoratorContext,
  target: ModelProperty,
  ...options: ModelProperty[]
): void {
  context.program.stateMap($lib.stateKeys.unless).set(target, options);
}

export function getUnless(
  program: Program,
  property: ModelProperty,
): ModelProperty[] | undefined {
  return program.stateMap($lib.stateKeys.unless).get(property);
}

export function $implicit(
  context: DecoratorContext,
  target: ModelProperty,
  path: string,
  ...options: ModelProperty[]
): void {
  context.program.stateMap($lib.stateKeys.implicit).set(target, { path, options });
}

export function getImplicit(
  program: Program,
  property: ModelProperty,
): Implicit | undefined {
  return program.stateMap($lib.stateKeys.implicit).get(property);
}

export function isOption(program: Program, property: ModelProperty): boolean {
  return (
    getLongNames(program, property) !== undefined ||
    getShortNames(program, property) !== undefined
  );
}
