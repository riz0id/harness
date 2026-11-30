import {
  emitFile,
  getDoc,
  getSourceLocation,
  getTypeName,
  isArrayModelType,
  isErrorModel,
  isRecordModelType,
  isTemplateDeclaration,
  navigateTypesInNamespace,
  resolvePath,
  type EmitContext,
  type Interface,
  type Model,
  type ModelProperty,
  type Operation,
  type Program,
  type Scalar,
  type Type,
  type Value,
} from "@typespec/compiler";
import { reportDiagnostic } from "./lib.js";

type Schema = Record<string, unknown>;

const SCALARS: Record<string, string> = {
  string: "string",
  boolean: "boolean",
  integer: "integer",
  float: "number",
  numeric: "number",
  decimal: "number",
};

const TOOL_NAME = /^[a-zA-Z0-9_-]{1,64}$/;

const OUTPUT_DIR = "schema";

export async function $onEmit(context: EmitContext): Promise<void> {
  const { program } = context;
  const interfaces: Interface[] = [];
  navigateTypesInNamespace(program.getGlobalNamespaceType(), {
    interface: (type) => {
      if (!isTemplateDeclaration(type) && isOwn(program, type)) interfaces.push(type);
    },
  });
  const files = interfaces.map((type) => ({
    path: resolvePath(context.emitterOutputDir, OUTPUT_DIR, `${type.name}.json`),
    content: JSON.stringify(interfaceSchema(program, type), null, 2) + "\n",
  }));
  if (program.hasError()) return;
  for (const file of files) await emitFile(program, file);
}

function isOwn(program: Program, type: Type): boolean {
  return program.getSourceFileLocationContext(getSourceLocation(type).file).type === "project";
}

function interfaceSchema(program: Program, type: Interface): Schema {
  return {
    name: type.name,
    description: getDoc(program, type),
    operations: [...type.operations.values()].flatMap((operation) => operationSchema(program, operation) ?? []),
  };
}

function operationSchema(program: Program, operation: Operation): Schema | undefined {
  if (!TOOL_NAME.test(operation.name)) {
    reportDiagnostic(program, { code: "invalid-tool-name", format: { name: operation.name }, target: operation });
  }
  const spreads = operation.parameters.sourceModels.filter((source) => source.usage === "spread");
  const input = spreads.length === 1 ? spreads[0].model : undefined;
  const variants = operation.returnType.kind === "Union"
    ? [...operation.returnType.variants.values()].map((variant) => variant.type)
    : [operation.returnType];
  const errors = variants.filter((variant) => isErrorModel(program, variant));
  const results = variants.filter((variant) => !isErrorModel(program, variant));
  if (
    !input?.name ||
    input.properties.size !== operation.parameters.properties.size ||
    input.derivedModels.length > 0 ||
    results.length !== 1
  ) {
    reportDiagnostic(program, { code: "unsupported-operation", format: { name: operation.name }, target: operation });
    return undefined;
  }
  return {
    name: operation.name,
    description: getDoc(program, operation),
    input_schema: objectSchema(program, input, new Set([input])),
    result: typeSchema(program, results[0], new Set()),
    errors: errors.map((error) => typeSchema(program, error, new Set())),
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
      const nested = new Set(inlining).add(type);
      const schema = type.derivedModels.length
        ? { anyOf: type.derivedModels.map((derived) => typeSchema(program, derived, nested)) }
        : objectSchema(program, type, nested);
      return described(schema, getDoc(program, type));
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
  reportDiagnostic(program, { code: "unsupported-type", format: { name: getTypeName(type) }, target: type });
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

function allProperties(model: Model): ModelProperty[] {
  return [...(model.baseModel ? allProperties(model.baseModel) : []), ...model.properties.values()];
}

function propertySchema(program: Program, property: ModelProperty, inlining: Set<Model>): Schema {
  const schema = described(typeSchema(program, property.type, inlining), getDoc(program, property));
  if (!property.defaultValue) return schema;
  const value = defaultValue(property.defaultValue);
  if (value === undefined) {
    reportDiagnostic(program, { code: "unsupported-default", format: { name: property.name }, target: property });
    return schema;
  }
  return { ...schema, default: value };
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
