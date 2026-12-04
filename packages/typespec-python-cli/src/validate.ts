import type { Model, ModelProperty, Program, Type } from "@typespec/compiler";
import {
  allProperties,
  arrayElement,
  getEffect,
  isArray,
  scalarBase,
} from "typespec-python";
import {
  getArgument,
  getFlagShorthands,
  getImplicit,
  getLongNames,
  getShorthands,
  getShortNames,
  getSwitch,
  getUnless,
  isOption,
} from "./decorators.js";
import { $lib, reportDiagnostic } from "./lib.js";

export function $onValidate(program: Program): void {
  const commands = new Set<string>();
  for (const [type, name] of program.stateMap($lib.stateKeys.command)) {
    if (commands.has(name)) {
      reportDiagnostic(program, {
        code: "duplicate-name",
        format: { name },
        target: type,
      });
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
    const element = arrayElement(property.type);
    const options = getUnless(program, property);
    if (
      options !== undefined &&
      (isOption(program, property) || !isNullable(property))
    ) {
      reportDiagnostic(program, {
        code: "invalid-unless",
        format: { name: property.name },
        target: property,
      });
    }
    for (const option of options ?? []) {
      if (
        !properties.includes(option) ||
        !isOption(program, option) ||
        isRequired(option)
      ) {
        reportDiagnostic(program, {
          code: "invalid-unless",
          messageId: "option",
          format: { name: option.name },
          target: property,
        });
      }
    }
    const implicit = getImplicit(program, property);
    if (
      implicit !== undefined &&
      (getEffect(program, property) === undefined ||
        !isArray(property) ||
        isOption(program, property))
    ) {
      reportDiagnostic(program, {
        code: "invalid-implicit",
        format: { name: property.name },
        target: property,
      });
    }
    for (const option of implicit?.options ?? []) {
      if (
        !properties.includes(option) ||
        !isOption(program, option) ||
        !isBoolean(option.type)
      ) {
        reportDiagnostic(program, {
          code: "invalid-implicit",
          messageId: "option",
          format: { name: option.name },
          target: property,
        });
      }
    }
    if (getArgument(program, property) !== undefined && isBoolean(element)) {
      reportDiagnostic(program, {
        code: "invalid-argument",
        format: { name: property.name },
        target: property,
      });
    }
    const switched = getSwitch(program, property);
    const off = switched?.off ?? [];
    if (
      switched !== undefined &&
      (!isBoolean(element) ||
        isArray(property) ||
        switched.on.length === 0 ||
        (off.length > 0 &&
          (property.optional
            ? property.defaultValue !== undefined
            : property.defaultValue === undefined)))
    ) {
      reportDiagnostic(program, {
        code: "invalid-switch",
        format: { name: property.name },
        target: property,
      });
    }
    for (const key of Object.keys(getShorthands(program, property))) {
      if (!shorthandKeys(property).includes(key)) {
        reportDiagnostic(program, {
          code: "invalid-shorthand-key",
          format: { name: property.name, key },
          target: property,
        });
      }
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
      ...off,
      ...getFlagShorthands(program, property).flatMap(({ names }) => names),
    ]) {
      if (names.has(name)) {
        reportDiagnostic(program, {
          code: "duplicate-name",
          messageId: "option",
          format: { name },
          target: property,
        });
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
    } else if (off.length === 0 && !defaultsToFalse(property)) {
      reportDiagnostic(program, {
        code: "flag-default",
        format: { name: property.name },
        target: property,
      });
    }
  }
  validatePositionals(program, positionals);
}

function validatePositionals(program: Program, positionals: ModelProperty[]): void {
  const arrays = positionals.filter(isArray);
  for (const property of arrays.slice(1)) {
    reportDiagnostic(program, {
      code: "ambiguous-positionals",
      format: { name: property.name },
      target: property,
    });
  }
  positionals.forEach((property, index) => {
    if (!isOptional(program, property)) return;
    if (
      arrays.length > 0 ||
      positionals
        .slice(index + 1)
        .some((later) => !isArray(later) && !isOptional(program, later))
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

function isBoolean(type: Type): boolean {
  return scalarBase(type, ["boolean"]) !== undefined;
}

function shorthandKeys(property: ModelProperty): string[] {
  if (isBoolean(property.type)) return ["true", "false"];
  return property.type.kind === "Enum" ? [...property.type.members.keys()] : [];
}

function defaultsToFalse(property: ModelProperty): boolean {
  const value = property.defaultValue;
  return (
    value !== undefined && value.valueKind === "BooleanValue" && value.value === false
  );
}

function isOptional(program: Program, property: ModelProperty): boolean {
  return (
    !isArray(property) &&
    getUnless(program, property) === undefined &&
    (property.optional || property.defaultValue !== undefined)
  );
}

function isRequired(property: ModelProperty): boolean {
  return (
    !isArray(property) && !property.optional && property.defaultValue === undefined
  );
}

function isNullable(property: ModelProperty): boolean {
  return !isArray(property) && property.optional && property.defaultValue === undefined;
}
