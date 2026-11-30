import type {
  DecoratorContext,
  Enum,
  EnumMember,
  EnumValue,
  Interface,
  Model,
  ModelProperty,
  Operation,
  Program,
  Scalar,
} from "@typespec/compiler";
import { $lib, reportDiagnostic } from "./lib.js";

export const PRINT_TOKENS = /\{\{|\}\}|\{([A-Za-z_][A-Za-z0-9_]*)\}|[{}]/g;

const PYTHON_TYPE = /^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$/;

export const $decorators = {
  TypeSpecPythonModels: {
    print: $print,
    pythonType: $pythonType,
    withContext: $withContext,
    sandboxed: $sandboxed,
    file: $file,
    nonempty: $nonempty,
  },
  Sandbox: {
    effect: $effect,
  },
};

export function $print(context: DecoratorContext, target: Model, template: string): void {
  const at = context.getArgumentTarget(0) ?? context.decoratorTarget;
  for (const [token, name] of template.matchAll(PRINT_TOKENS)) {
    if (token === "{" || token === "}") {
      reportDiagnostic(context.program, { code: "invalid-print-template", format: { template }, target: at });
    } else if (name !== undefined && !hasProperty(target, name)) {
      reportDiagnostic(context.program, { code: "unknown-print-field", format: { name }, target: at });
    }
  }
  context.program.stateMap($lib.stateKeys.print).set(target, template);
}

export function getPrint(program: Program, model: Model): string | undefined {
  return program.stateMap($lib.stateKeys.print).get(model);
}

export function $pythonType(context: DecoratorContext, target: Scalar | Enum | Model, name: string): void {
  if (!PYTHON_TYPE.test(name)) {
    reportDiagnostic(context.program, {
      code: "invalid-python-type",
      format: { name },
      target: context.getArgumentTarget(0) ?? context.decoratorTarget,
    });
  }
  context.program.stateMap($lib.stateKeys.pythonType).set(target, name);
}

export function getPythonType(program: Program, type: Scalar | Enum | Model): string | undefined {
  return program.stateMap($lib.stateKeys.pythonType).get(type);
}

export function $effect(context: DecoratorContext, target: Operation, effect: EnumValue): void {
  context.program.stateMap($lib.stateKeys.effect).set(target, effect.value);
}

export function getEffect(program: Program, operation: Operation): EnumMember | undefined {
  return program.stateMap($lib.stateKeys.effect).get(operation);
}

export function $withContext(context: DecoratorContext, target: Interface, type: Scalar): void {
  context.program.stateMap($lib.stateKeys.context).set(target, type);
}

export function getContext(program: Program, target: Interface): Scalar | undefined {
  return program.stateMap($lib.stateKeys.context).get(target);
}

export function $sandboxed(context: DecoratorContext, target: ModelProperty): void {
  context.program.stateSet($lib.stateKeys.sandboxed).add(target);
}

export function isSandboxed(program: Program, property: ModelProperty): boolean {
  return program.stateSet($lib.stateKeys.sandboxed).has(property);
}

export function $file(context: DecoratorContext, target: ModelProperty): void {
  context.program.stateSet($lib.stateKeys.file).add(target);
}

export function isFile(program: Program, property: ModelProperty): boolean {
  return program.stateSet($lib.stateKeys.file).has(property);
}

export function $nonempty(context: DecoratorContext, target: ModelProperty): void {
  context.program.stateSet($lib.stateKeys.nonempty).add(target);
}

export function isNonempty(program: Program, property: ModelProperty): boolean {
  return program.stateSet($lib.stateKeys.nonempty).has(property);
}

function hasProperty(model: Model | undefined, name: string): boolean {
  return model !== undefined && (model.properties.has(name) || hasProperty(model.baseModel, name));
}
