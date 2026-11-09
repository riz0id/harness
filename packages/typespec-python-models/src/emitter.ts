import {
  emitFile,
  getBaseFileName,
  getDoc,
  getSourceLocation,
  getTypeName,
  isArrayModelType,
  isErrorModel,
  isRecordModelType,
  isStdNamespace,
  isTemplateDeclaration,
  isTemplateInstance,
  navigateTypesInNamespace,
  resolvePath,
  type BooleanLiteral,
  type EmitContext,
  type Enum,
  type EnumMember,
  type IndeterminateEntity,
  type MixedParameterConstraint,
  type Model,
  type ModelProperty,
  type Namespace,
  type NumericLiteral,
  type Program,
  type Scalar,
  type StringLiteral,
  type TemplateParameter,
  type Type,
  type TypeMapper,
  type Union,
  type Value,
} from "@typespec/compiler";
import {
  addImport,
  anonymous,
  checkIdentifier,
  renderImports,
  unsupported,
  type Context,
} from "./context.js";
import { getPrint, getPythonType, PRINT_TOKENS } from "./decorators.js";
import { reportDiagnostic } from "./lib.js";

interface Declarations {
  enums: Enum[];
  unions: (Union & { name: string })[];
  models: Model[];
  scalars: Scalar[];
}

interface EnumMemberSpec {
  name: string;
  value: string | number;
  doc: string | undefined;
  target: Type;
}

type LiteralType = StringLiteral | NumericLiteral | BooleanLiteral | EnumMember;

type DeclaredParameter = TemplateParameter & { constraint?: MixedParameterConstraint; default?: Type | Value };

const SCALARS: Record<string, string> = {
  string: "str",
  boolean: "bool",
  bytes: "bytes",
  numeric: "float",
  integer: "int",
  float: "float",
  decimal: "Decimal",
  plainDate: "datetime.date",
  plainTime: "datetime.time",
  utcDateTime: "datetime.datetime",
  offsetDateTime: "datetime.datetime",
  duration: "datetime.timedelta",
};

export async function $onEmit(context: EmitContext): Promise<void> {
  const { program } = context;
  const modules = collect({ program, imports: new Map(), module: "" });
  const files = [...modules].map(([module, declarations]) => ({
    path: resolvePath(context.emitterOutputDir, "spec", ...(module ? [module] : []), "__init__.py"),
    content: render({ program, imports: new Map(), module }, declarations),
  }));
  if (program.hasError()) return;
  for (const file of files) await emitFile(program, file);
}

function render(ctx: Context, { enums, unions, models, scalars }: Declarations): string {
  const blocks = [
    ...enums.map((type) => renderEnum(ctx, type.name, getDoc(ctx.program, type), enumMembers(ctx, type))),
    ...unions.map((union) => renderUnion(ctx, union)),
    ...scalars.map((scalar) => renderScalar(ctx, scalar)),
    ...orderModels(models).map((model) => renderModel(ctx, model)),
  ];
  return [renderImports(ctx), ...blocks].filter(Boolean).join("\n\n\n") + "\n";
}

function collect(ctx: Context): Map<string, Declarations> {
  const modules = new Map<string, Declarations>([["", { enums: [], unions: [], models: [], scalars: [] }]]);
  const names = new Map<string, Set<string>>();
  const files = new Map<string, string>();
  for (const [path, script] of ctx.program.sourceFiles) {
    if (path === entryFile(ctx.program) || ctx.program.getSourceFileLocationContext(script.file).type !== "project") {
      continue;
    }
    const module = moduleName(path);
    checkIdentifier(ctx, module, script);
    if (files.has(module)) {
      reportDiagnostic(ctx.program, { code: "duplicate-module", format: { name: module }, target: script });
    }
    files.set(module, path);
  }
  const declare = (type: Enum | Union | Model | Scalar): Declarations | undefined => {
    if (!isNamed(type) || !type.namespace || inTypeSpecNamespace(type.namespace) || isTemplateInstance(type)) {
      return undefined;
    }
    const module = moduleOf(ctx.program, type);
    const seen = names.get(module) ?? new Set<string>();
    if (seen.has(type.name)) {
      reportDiagnostic(ctx.program, { code: "duplicate-name", format: { name: type.name }, target: type });
    }
    seen.add(type.name);
    names.set(module, seen);
    checkIdentifier(ctx, type.name, type);
    const declarations = modules.get(module) ?? { enums: [], unions: [], models: [], scalars: [] };
    modules.set(module, declarations);
    return declarations;
  };
  navigateTypesInNamespace(
    ctx.program.getGlobalNamespaceType(),
    {
      enum: (type) => {
        declare(type)?.enums.push(type);
      },
      union: (type) => {
        if (isNamed(type)) declare(type)?.unions.push(type);
      },
      model: (type) => {
        if (!isArrayModelType(type) && !isRecordModelType(type)) declare(type)?.models.push(type);
      },
      scalar: (type) => {
        if (getPythonType(ctx.program, type) === undefined) declare(type)?.scalars.push(type);
      },
    },
    { includeTemplateDeclaration: true },
  );
  return modules;
}

function entryFile(program: Program): string | undefined {
  for (const [path, script] of program.sourceFiles) {
    if (program.getSourceFileLocationContext(script.file).type === "project") return path;
  }
  return undefined;
}

function moduleName(path: string): string {
  return getBaseFileName(path).replace(/\.tsp$/, "");
}

function moduleOf(program: Program, type: Type): string {
  const path = getSourceLocation(type).file.path;
  return path === entryFile(program) ? "" : moduleName(path);
}

function named(ctx: Context, type: Type, name: string): string {
  const module = moduleOf(ctx.program, type);
  if (module !== ctx.module) addImport(ctx, ctx.module ? `..${module}` : `.${module}`, name);
  return name;
}

function isNamed<T extends { name?: string }>(type: T): type is T & { name: string } {
  return Boolean(type.name);
}

function inTypeSpecNamespace(namespace: Namespace): boolean {
  for (let current: Namespace | undefined = namespace; current; current = current.namespace) {
    if (isStdNamespace(current)) return true;
  }
  return false;
}

function orderModels(models: Model[]): Model[] {
  const byName = new Map(models.map((model) => [model.name, model]));
  const ordered = new Set<Model>();
  const visiting = new Set<Model>();
  const visit = (type: Type): void => {
    if (type.kind === "Union") return type.variants.forEach((variant) => visit(variant.type));
    if (type.kind === "Tuple") return type.values.forEach(visit);
    if (type.kind !== "Model") return;
    type.templateMapper?.args.forEach((arg) => arg.entityKind === "Type" && visit(arg));
    const model = byName.get(type.name);
    if (!model || ordered.has(model) || visiting.has(model)) return;
    visiting.add(model);
    if (model.baseModel) visit(model.baseModel);
    ordered.add(model);
  };
  models.forEach(visit);
  return [...ordered];
}

function renderClass(header: string, body: string[]): string {
  return [header, ...(body.length ? body : ["    pass"])].join("\n");
}

function renderModel(ctx: Context, model: Model): string {
  addImport(ctx, "dataclasses", "dataclass");
  const template = getPrint(ctx.program, model);
  const body = [
    ...docLines(getDoc(ctx.program, model)),
    ...[...model.properties.values()].flatMap((p) => renderField(ctx, p)),
    ...(template === undefined ? [] : renderPrint(ctx, template)),
  ];
  const name = `${model.name}${typeParameters(ctx, model)}`;
  const bases = [
    ...(model.baseModel ? [pyType(ctx, model.baseModel)] : []),
    ...(isErrorModel(ctx.program, model) && !(model.baseModel && isErrorModel(ctx.program, model.baseModel))
      ? ["Exception"]
      : []),
  ];
  const header = bases.length ? `class ${name}(${bases.join(", ")}):` : `class ${name}:`;
  return `@dataclass(kw_only=True)\n${renderClass(header, body)}`;
}

function renderPrint(ctx: Context, template: string): string[] {
  addImport(ctx, "typing", "Self");
  addImport(ctx, "typing", "override");
  const text = pyPrimitive(template).replace(PRINT_TOKENS, (token: string, name?: string) =>
    name === undefined ? token : `{self.${name}}`,
  );
  return ["", "    @override", "    def __str__(self: Self) -> str:", `        return f${text}`];
}

function renderField(ctx: Context, property: ModelProperty): string[] {
  checkIdentifier(ctx, property.name, property);
  const annotation = pyType(ctx, property.type);
  const field = property.defaultValue
    ? `${annotation} = ${pyDefault(ctx, property, property.defaultValue)}`
    : property.optional
      ? `${annotation} | None = None`
      : annotation;
  return [`    ${property.name}: ${field}`, ...docLines(getDoc(ctx.program, property))];
}

function renderUnion(ctx: Context, union: Union & { name: string }): string {
  const doc = getDoc(ctx.program, union);
  const name = `${union.name}${typeParameters(ctx, union)}`;
  if (union.variants.size === 0) return renderClass(`class ${name}:`, docLines(doc));
  const members = unionEnumMembers(ctx, union);
  if (members) return renderEnum(ctx, union.name, doc, members);
  return `type ${name} = ${[...union.variants.values()].map((v) => pyType(ctx, v.type)).join(" | ")}`;
}

function typeParameters(ctx: Context, type: Model | Union): string {
  if (!isTemplateDeclaration(type)) return "";
  const parameters = type.node.templateParameters.map((node) => {
    const parameter = ctx.program.checker.getTypeForNode(node) as DeclaredParameter;
    checkIdentifier(ctx, node.id.sv, parameter);
    const bound = parameter.constraint?.type ?? parameter.constraint?.valueType;
    const constraint = bound ? `: ${pyType(ctx, bound)}` : "";
    const fallback = parameter.default ? ` = ${pyArgument(ctx, parameter.default)}` : "";
    return `${node.id.sv}${constraint}${fallback}`;
  });
  return `[${parameters.join(", ")}]`;
}

function renderScalar(ctx: Context, scalar: Scalar): string {
  return `type ${scalar.name} = ${scalar.baseScalar ? pyType(ctx, scalar.baseScalar) : unsupported(ctx, scalar)}`;
}

function renderEnum(ctx: Context, name: string, doc: string | undefined, members: EnumMemberSpec[]): string {
  const base = members.every((m) => typeof m.value === "string")
    ? "StrEnum"
    : members.every((m) => Number.isInteger(m.value))
      ? "IntEnum"
      : "Enum";
  addImport(ctx, "enum", base);
  const body = [
    ...docLines(doc),
    ...members.flatMap((m) => {
      checkIdentifier(ctx, m.name, m.target);
      return [`    ${m.name} = ${pyPrimitive(m.value)}`, ...docLines(m.doc)];
    }),
  ];
  return renderClass(`class ${name}(${base}):`, body);
}

function enumMembers(ctx: Context, type: Enum): EnumMemberSpec[] {
  return [...type.members.values()].map((member) => ({
    name: constantName(member.name),
    value: member.value ?? member.name,
    doc: getDoc(ctx.program, member),
    target: member,
  }));
}

function unionEnumMembers(ctx: Context, union: Union): EnumMemberSpec[] | undefined {
  const members: EnumMemberSpec[] = [];
  for (const variant of union.variants.values()) {
    const type = variant.type;
    if (type.kind !== "String" && !(type.kind === "Number" && type.numericValue.isInteger)) return undefined;
    members.push({
      name: constantName(typeof variant.name === "string" ? variant.name : String(type.value)),
      value: type.value,
      doc: getDoc(ctx.program, variant),
      target: variant,
    });
  }
  return new Set(members.map((m) => typeof m.value)).size === 1 ? members : undefined;
}

function pyType(ctx: Context, type: Type): string {
  switch (type.kind) {
    case "Intrinsic":
      if (type.name === "null") return "None";
      if (type.name === "unknown") return "object";
      break;
    case "Scalar": {
      const python = getPythonType(ctx.program, type);
      if (python !== undefined) {
        const dot = python.lastIndexOf(".");
        addImport(ctx, python.slice(0, dot), python.slice(dot + 1));
        return python.slice(dot + 1);
      }
      if (!type.namespace || !isStdNamespace(type.namespace)) return named(ctx, type, type.name);
      for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
        if (scalar.name in SCALARS) return importScalar(ctx, SCALARS[scalar.name]);
      }
      break;
    }
    case "Model":
      if (isArrayModelType(type)) return `list[${pyType(ctx, type.indexer.value)}]`;
      if (isRecordModelType(type)) return `dict[str, ${pyType(ctx, type.indexer.value)}]`;
      if (!type.name) return anonymous(ctx, type);
      if (!isTemplateInstance(type)) return named(ctx, type, type.name);
      if (type.namespace && !inTypeSpecNamespace(type.namespace)) {
        return pyInstance(ctx, named(ctx, type, type.name), type.templateMapper);
      }
      break;
    case "TemplateParameter":
      return getTypeName(type);
    case "Enum":
      return named(ctx, type, type.name);
    case "EnumMember":
    case "String":
    case "Number":
    case "Boolean":
      addImport(ctx, "typing", "Literal");
      return `Literal[${pyLiteral(ctx, type)}]`;
    case "Tuple":
      return `tuple[${type.values.map((v) => pyType(ctx, v)).join(", ")}]`;
    case "Union": {
      if (type.name) {
        const name = named(ctx, type, type.name);
        return isTemplateInstance(type) ? pyInstance(ctx, name, type.templateMapper) : name;
      }
      const variants = [...type.variants.values()].map((v) => v.type);
      if (variants.every(isLiteral)) return anonymous(ctx, type);
      return variants.map((v) => pyType(ctx, v)).join(" | ");
    }
  }
  return unsupported(ctx, type);
}

function pyInstance(ctx: Context, name: string, mapper: TypeMapper): string {
  return `${name}[${mapper.args.map((arg) => pyArgument(ctx, arg)).join(", ")}]`;
}

function pyArgument(ctx: Context, arg: Type | Value | IndeterminateEntity): string {
  if (arg.entityKind === "Type") return pyType(ctx, arg);
  if (arg.entityKind === "Indeterminate") return pyType(ctx, arg.type);
  const python = pyValue(ctx, arg);
  if (python === undefined) return unsupported(ctx, arg.type);
  addImport(ctx, "typing", "Literal");
  return `Literal[${python}]`;
}

function pyValue(ctx: Context, value: Value): string | undefined {
  switch (value.valueKind) {
    case "EnumValue":
      return pyLiteral(ctx, value.value);
    case "StringValue":
    case "BooleanValue":
      return pyPrimitive(value.value);
    case "NumericValue":
      return value.value.toString();
  }
  return undefined;
}

function pyDefault(ctx: Context, property: ModelProperty, value: Value): string {
  const python = pyValue(ctx, value);
  if (python === undefined) {
    reportDiagnostic(ctx.program, { code: "unsupported-default", format: { name: property.name }, target: property });
    return "None";
  }
  const type = property.type;
  if (type.kind === "Union" && type.name) {
    const member = unionEnumMembers(ctx, type)?.find((m) => pyPrimitive(m.value) === python);
    if (member) return `${named(ctx, type, type.name)}.${member.name}`;
  }
  return python;
}

function isLiteral(type: Type): type is LiteralType {
  return type.kind === "String" || type.kind === "Number" || type.kind === "Boolean" || type.kind === "EnumMember";
}

function pyLiteral(ctx: Context, type: LiteralType): string {
  return type.kind === "EnumMember"
    ? `${named(ctx, type.enum, type.enum.name)}.${constantName(type.name)}`
    : pyPrimitive(type.value);
}

function pyPrimitive(value: string | number | boolean): string {
  if (typeof value === "string") return JSON.stringify(value);
  if (typeof value === "boolean") return value ? "True" : "False";
  return String(value);
}

function importScalar(ctx: Context, python: string): string {
  if (python === "Decimal") addImport(ctx, "decimal", "Decimal");
  if (python.startsWith("datetime.")) addImport(ctx, "datetime");
  return python;
}

function constantName(name: string): string {
  return name
    .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
    .replace(/[^A-Za-z0-9]+/g, "_")
    .toUpperCase();
}

function docLines(doc: string | undefined): string[] {
  if (!doc) return [];
  let text = doc.replaceAll("\\", "\\\\").replaceAll('"""', '\\"""');
  if (text.endsWith('"')) text = `${text.slice(0, -1)}\\"`;
  const lines = text.split("\n").map((line, i) => (i && line ? `    ${line}` : line));
  return [`    """${lines.join("\n")}"""`];
}
