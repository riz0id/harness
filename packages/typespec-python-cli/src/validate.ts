import {
  isArrayModelType,
  type Model,
  type ModelProperty,
  type Program,
  type Scalar,
  type Type,
} from "@typespec/compiler";
import { getLongNames, getShortNames, getSwitch, getUnless, isOption } from "./decorators.js";
import { $lib, reportDiagnostic } from "./lib.js";

export function $onValidate(program: Program): void {
  const commands = new Set<string>();
  for (const [type, name] of program.stateMap($lib.stateKeys.command)) {
    if (commands.has(name)) {
      reportDiagnostic(program, { code: "duplicate-name", format: { name }, target: type });
    }
    commands.add(name);
    validateCommand(program, type as Model);
  }
}

function validateCommand(program: Program, model: Model): void {
  const names = new Set<string>();
  const positionals: ModelProperty[] = [];
  const properties = allProperties(model);
  for (const property of properties) {
    const element = elementType(property);
    const options = getUnless(program, property);
    if (options !== undefined && (isOption(program, property) || !isNullable(property))) {
      reportDiagnostic(program, { code: "invalid-unless", format: { name: property.name }, target: property });
    }
    for (const option of options ?? []) {
      if (!properties.includes(option) || !isOption(program, option) || isRequired(option)) {
        reportDiagnostic(program, {
          code: "invalid-unless",
          messageId: "option",
          format: { name: option.name },
          target: property,
        });
      }
    }
    const off = getSwitch(program, property)?.off;
    if (off !== undefined && (!isBoolean(element) || !isNullable(property))) {
      reportDiagnostic(program, { code: "invalid-switch", format: { name: property.name }, target: property });
    }
    if (!isOption(program, property)) {
      if (isBoolean(element)) {
        reportDiagnostic(program, {
          code: "unsupported-type",
          messageId: "positional",
          format: { name: property.name },
          target: property,
        });
      }
      positionals.push(property);
      continue;
    }
    for (const name of [
      ...(getLongNames(program, property) ?? []),
      ...(getShortNames(program, property) ?? []),
      ...(off ?? []),
    ]) {
      if (names.has(name)) {
        reportDiagnostic(program, { code: "duplicate-name", messageId: "option", format: { name }, target: property });
      }
      names.add(name);
    }
    if (!isBoolean(element)) continue;
    if (isArray(property)) {
      reportDiagnostic(program, {
        code: "unsupported-type",
        messageId: "repeated",
        format: { name: property.name },
        target: property,
      });
    } else if (off === undefined && !defaultsToFalse(property)) {
      reportDiagnostic(program, { code: "flag-default", format: { name: property.name }, target: property });
    }
  }
  validatePositionals(program, positionals);
}

function validatePositionals(program: Program, positionals: ModelProperty[]): void {
  const arrays = positionals.filter(isArray);
  for (const property of arrays.slice(1)) {
    reportDiagnostic(program, { code: "ambiguous-positionals", format: { name: property.name }, target: property });
  }
  positionals.forEach((property, index) => {
    if (!isOptional(program, property)) return;
    if (
      arrays.length > 0 ||
      positionals.slice(index + 1).some((later) => !isArray(later) && !isOptional(program, later))
    ) {
      reportDiagnostic(program, {
        code: "ambiguous-positionals",
        messageId: "optional",
        format: { name: property.name },
        target: property,
      });
    }
  });
}

export function allProperties(model: Model): ModelProperty[] {
  return [...(model.baseModel ? allProperties(model.baseModel) : []), ...model.properties.values()];
}

export function isArray(property: ModelProperty): boolean {
  return property.type.kind === "Model" && isArrayModelType(property.type);
}

export function elementType(property: ModelProperty): Type {
  const { type } = property;
  return type.kind === "Model" && isArrayModelType(type) ? type.indexer.value : type;
}

function isBoolean(type: Type): boolean {
  if (type.kind !== "Scalar") return false;
  for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
    if (scalar.name === "boolean") return true;
  }
  return false;
}

function defaultsToFalse(property: ModelProperty): boolean {
  const value = property.defaultValue;
  return value !== undefined && value.valueKind === "BooleanValue" && value.value === false;
}

function isOptional(program: Program, property: ModelProperty): boolean {
  return (
    !isArray(property) &&
    getUnless(program, property) === undefined &&
    (property.optional || property.defaultValue !== undefined)
  );
}

function isRequired(property: ModelProperty): boolean {
  return !isArray(property) && !property.optional && property.defaultValue === undefined;
}

function isNullable(property: ModelProperty): boolean {
  return !isArray(property) && property.optional && property.defaultValue === undefined;
}
