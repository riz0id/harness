import type { DecoratorContext, Program } from "@typespec/compiler";
import { StateKeys } from "./lib.js";

type Recorded = Map<string, unknown[]>;

function record(context: DecoratorContext, target: object, name: string, args: unknown[]): void {
  const store = context.program.stateMap(StateKeys.arguments) as Map<object, Recorded>;
  const recorded: Recorded = store.get(target) ?? new Map<string, unknown[]>();
  recorded.set(name, args);
  store.set(target, recorded);
}

function decorator(name: string) {
  return (context: DecoratorContext, target: object, ...args: unknown[]): void => {
    record(context, target, name, args);
  };
}

export function argumentsOf(program: Program, target: object, name: string): unknown[] | undefined {
  const store = program.stateMap(StateKeys.arguments) as Map<object, Recorded>;
  return store.get(target)?.get(name);
}

export const $decorators = {
  Cli: {
    command: decorator("command"),
    forms: decorator("forms"),
    form: decorator("form"),
    note: decorator("note"),
    order: decorator("order"),
    section: decorator("section"),
    exclusive: decorator("exclusive"),
    requires: decorator("requires"),
    operators: decorator("operators"),
    token: decorator("token"),
    tuple: decorator("tuple"),
    short: decorator("short"),
    long: decorator("long"),
    word: decorator("word"),
    close: decorator("close"),
    negate: decorator("negate"),
    value: decorator("value"),
    valueName: decorator("valueName"),
    implicit: decorator("implicit"),
    default: decorator("default"),
    expands: decorator("expands"),
    count: decorator("count"),
    separator: decorator("separator"),
    levels: decorator("levels"),
    vars: decorator("vars"),
    kind: decorator("kind"),
    stdin: decorator("stdin"),
    conflicts: decorator("conflicts"),
    overrides: decorator("overrides"),
    attach: decorator("attach"),
    aliases: decorator("aliases"),
    implied: decorator("implied"),
    listClose: decorator("listClose"),
  },
};
