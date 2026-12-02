import {
  getDoc,
  getTypeName,
  isArrayModelType,
  isRecordModelType,
  type Model,
  type ModelProperty,
  type Operation,
  type Program,
  type Scalar,
  type Type,
  type Value,
} from "@typespec/compiler";
import { reportDiagnostic } from "./lib.js";

export type Schema = Record<string, unknown>;

const SCALARS: Record<string, string> = {
  string: "string",
  boolean: "boolean",
  integer: "integer",
  float: "number",
  numeric: "number",
  decimal: "number",
};

export function toolDefinition(program: Program, operation: Operation, input: Model): Schema {
  return {
    name: operation.name,
    description: getDoc(program, operation),
    input_schema: objectSchema(program, input, new Set([input])),
  };
}

function typeSchema(program: Program, type: Type, inlining: Set<Model>): Schema {
  switch (type.kind) {
    case "Intrinsic":
      if (type.name === "null") return { type: "null" };
      break;
    case "Scalar":
      for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
        if (Object.hasOwn(SCALARS, scalar.name)) return { type: SCALARS[scalar.name] };
      }
      break;
    case "Model": {
      if (isArrayModelType(type)) return { type: "array", items: typeSchema(program, type.indexer.value, inlining) };
      if (isRecordModelType(type)) break;
      if (!type.name) {
        reportDiagnostic(program, { code: "anonymous-type", format: { name: getTypeName(type) }, target: type });
        return {};
      }
      if (inlining.has(type)) {
        reportDiagnostic(program, { code: "recursive-model", format: { name: type.name }, target: type });
        return {};
      }
      return described(objectSchema(program, type, new Set(inlining).add(type)), getDoc(program, type));
    }
    case "Enum":
      return { enum: [...type.members.values()].map((member) => member.value ?? member.name) };
    case "String":
    case "Number":
    case "Boolean":
      return { const: type.value };
    case "Union":
      if (type.name) break;
      return { anyOf: [...type.variants.values()].map((variant) => typeSchema(program, variant.type, inlining)) };
  }
  reportDiagnostic(program, {
    code: "unsupported-type",
    messageId: "schema",
    format: { name: getTypeName(type) },
    target: type,
  });
  return {};
}

function objectSchema(program: Program, model: Model, inlining: Set<Model>): Schema {
  const properties = allProperties(model);
  return {
    type: "object",
    properties: Object.fromEntries(
      properties.map((property) => [property.name, propertySchema(program, property, inlining)]),
    ),
    required: properties.filter((property) => !property.optional && !property.defaultValue).map(({ name }) => name),
    additionalProperties: false,
  };
}

export function allProperties(model: Model): ModelProperty[] {
  return [...(model.baseModel ? allProperties(model.baseModel) : []), ...model.properties.values()];
}

function propertySchema(program: Program, property: ModelProperty, inlining: Set<Model>): Schema {
  const schema = described(typeSchema(program, property.type, inlining), getDoc(program, property));
  if (!property.defaultValue) return schema;
  const value = defaultValue(property.defaultValue);
  return value === undefined ? schema : { ...schema, default: value };
}

function defaultValue(value: Value): string | number | boolean | undefined {
  switch (value.valueKind) {
    case "StringValue":
    case "BooleanValue":
      return value.value;
    case "NumericValue":
      return value.value.asNumber() ?? undefined;
    case "EnumValue":
      return value.value.value ?? value.value.name;
  }
  return undefined;
}

function described(schema: Schema, description: string | undefined): Schema {
  if (description === undefined) return schema;
  const { type, description: _replaced, ...rest } = schema;
  return type === undefined ? { description, ...rest } : { type, description, ...rest };
}
