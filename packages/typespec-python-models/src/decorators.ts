import type { DecoratorContext, Model, Program } from "@typespec/compiler";
import { $lib, reportDiagnostic } from "./lib.js";

export const PRINT_TOKENS = /\{\{|\}\}|\{([A-Za-z_][A-Za-z0-9_]*)\}|[{}]/g;

export const $decorators = { TypeSpecPythonModels: { print: $print } };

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

function hasProperty(model: Model | undefined, name: string): boolean {
  return model !== undefined && (model.properties.has(name) || hasProperty(model.baseModel, name));
}
