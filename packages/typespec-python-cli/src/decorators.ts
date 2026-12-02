import type {
  DecoratorContext,
  Model,
  ModelProperty,
  Program,
} from "@typespec/compiler";
import { $lib, reportDiagnostic } from "./lib.js";

const COMMAND_NAME = /^[^\s/]+$/;

const LONG_NAME = /^--[^\s=-][^\s=]*$/;

const SHORT_NAME = /^-[^\s-]$/;

const SWITCH_NAME = new RegExp(`${LONG_NAME.source}|${SHORT_NAME.source}`);

const LONG_PREFIX = "--";

export interface Switch {
  on: string[];
  off: string[];
}

export const $decorators = {
  TypeSpecPythonCLI: {
    command: $command,
    long_name: $longName,
    short_name: $shortName,
    switch: $switch,
    unless: $unless,
  },
};

export function $command(context: DecoratorContext, target: Model, name: string): void {
  if (!COMMAND_NAME.test(name)) {
    reportDiagnostic(context.program, {
      code: "invalid-name",
      format: { name },
      target: context.getArgumentTarget(0) ?? context.decoratorTarget,
    });
  }
  context.program.stateMap($lib.stateKeys.command).set(target, name);
}

export function getCommand(program: Program, model: Model): string | undefined {
  return program.stateMap($lib.stateKeys.command).get(model);
}

export function $longName(
  context: DecoratorContext,
  target: ModelProperty,
  ...names: string[]
): void {
  checkNames(context, names, LONG_NAME, "long");
  context.program.stateMap($lib.stateKeys.longName).set(target, names);
}

export function $shortName(
  context: DecoratorContext,
  target: ModelProperty,
  ...names: string[]
): void {
  checkNames(context, names, SHORT_NAME, "short");
  context.program.stateMap($lib.stateKeys.shortName).set(target, names);
}

export function $switch(
  context: DecoratorContext,
  target: ModelProperty,
  on: string[],
  off: string[],
): void {
  checkNames(context, on, SWITCH_NAME, "switch", 0);
  checkNames(context, off, SWITCH_NAME, "switch", 1);
  context.program.stateMap($lib.stateKeys.switch).set(target, { on, off });
}

function checkNames(
  context: DecoratorContext,
  names: string[],
  pattern: RegExp,
  messageId: "long" | "short" | "switch",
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
  return namesOf(program, property, $lib.stateKeys.longName, true);
}

export function getShortNames(
  program: Program,
  property: ModelProperty,
): string[] | undefined {
  return namesOf(program, property, $lib.stateKeys.shortName, false);
}

function namesOf(
  program: Program,
  property: ModelProperty,
  key: symbol,
  long: boolean,
): string[] | undefined {
  const declared: string[] = program.stateMap(key).get(property) ?? [];
  const on = getSwitch(program, property)?.on ?? [];
  const names = [
    ...declared,
    ...on.filter((name) => name.startsWith(LONG_PREFIX) === long),
  ];
  return names.length ? names : undefined;
}

export function getSwitch(
  program: Program,
  property: ModelProperty,
): Switch | undefined {
  return program.stateMap($lib.stateKeys.switch).get(property);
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

export function isOption(program: Program, property: ModelProperty): boolean {
  return (
    getLongNames(program, property) !== undefined ||
    getShortNames(program, property) !== undefined
  );
}
