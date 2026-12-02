import {
  type EnumMember,
  isArrayModelType,
  type Model,
  type ModelProperty,
  type Program,
  type Scalar,
  type Type,
} from "@typespec/compiler";
import { $lib } from "./lib.js";

export const PYTHON_SCALARS: Record<string, string> = {
  string: "str",
  boolean: "bool",
  integer: "int",
  float: "float",
  numeric: "float",
};

export function allProperties(model: Model): ModelProperty[] {
  return [
    ...(model.baseModel ? allProperties(model.baseModel) : []),
    ...model.properties.values(),
  ];
}

export function isArray(property: ModelProperty): boolean {
  return property.type.kind === "Model" && isArrayModelType(property.type);
}

export function arrayElement(type: Type): Type {
  return type.kind === "Model" && isArrayModelType(type) ? type.indexer.value : type;
}

export function scalarBase(type: Type, names: readonly string[]): string | undefined {
  if (type.kind !== "Scalar") return undefined;
  for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
    if (names.includes(scalar.name)) return scalar.name;
  }
  return undefined;
}

export function setPythonType(program: Program, type: Type, name: string): void {
  program.stateMap($lib.stateKeys.pythonType).set(type, name);
}

export function getPythonType(program: Program, type: Type): string | undefined {
  return program.stateMap($lib.stateKeys.pythonType).get(type);
}

export function setEffect(
  program: Program,
  property: ModelProperty,
  effect: EnumMember,
): void {
  program.stateMap($lib.stateKeys.effect).set(property, effect);
}

export function getEffect(
  program: Program,
  property: ModelProperty,
): EnumMember | undefined {
  return program.stateMap($lib.stateKeys.effect).get(property);
}
