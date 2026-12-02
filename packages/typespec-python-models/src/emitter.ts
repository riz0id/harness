import { existsSync, readFileSync } from "node:fs";
import {
  emitFile,
  getDirectoryPath,
  getDoc,
  getMaxValue,
  getMinValue,
  getRelativePathFromDirectory,
  getSourceLocation,
  getTypeName,
  isArrayModelType,
  isErrorModel,
  isRecordModelType,
  isStdNamespace,
  isTemplateDeclaration,
  isTemplateInstance,
  navigateTypesInNamespace,
  joinPaths,
  resolvePath,
  type BooleanLiteral,
  type EmitContext,
  type Enum,
  type EnumMember,
  type IndeterminateEntity,
  type Interface,
  type MixedParameterConstraint,
  type Model,
  type ModelProperty,
  type Namespace,
  type NumericLiteral,
  type Operation,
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
import {
  getEffect,
  getParseError,
  getParseErrors,
  getPrint,
  getPythonType,
  PRINT_TOKENS,
} from "./decorators.js";
import { reportDiagnostic } from "./lib.js";
import { allProperties, toolDefinition } from "./schema.js";

interface Declarations {
  enums: Enum[];
  unions: (Union & { name: string })[];
  models: Model[];
  scalars: Scalar[];
  interfaces: Interface[];
}

export interface Source {
  module: string;
  external: boolean;
}

interface FieldSpec {
  property: ModelProperty;
  effect: EnumMember;
}

interface OperationSpec {
  operation: Operation;
  input: Model;
  output: Type;
  fields: FieldSpec[];
}

export interface EnumMemberSpec {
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

const GENERATED_HEADER = "# Generated from TypeSpec. Do not edit.";

const ACCESS_TYPE = "sandbox.spec.Access";

const GLOB_TYPE = "sandbox.Glob";

const SANDBOX_TYPE = "sandbox.Sandbox";

const SANDBOX_ATTRIBUTE = "sandbox";

const CONVERTER = "CONVERTER";

const ERRORS = "ERRORS";

const TOOL_MODULE = "tool";

const TOOL_ENUM = "Tools";

const RUNTIME_MODULE = "runtime";

const CATTRS_FILE = "cattrs";

const TOOL_FILE = "tool";

const BASE_TOOL = "Tool";

const OPS = "ops";

const CALL = "call";

const STRUCTURE_LIST = "structure_list";

const DESCRIBE = "describe";

const PARSE_HOOKS: { name: string; type: string; invalid: string; expected: string }[] = [
  { name: "structure_str", type: "str", invalid: "not isinstance(value, str)", expected: "a string" },
  {
    name: "structure_int",
    type: "int",
    invalid: "isinstance(value, bool) or not isinstance(value, int)",
    expected: "an integer",
  },
  {
    name: "structure_float",
    type: "float",
    invalid: "isinstance(value, bool) or not isinstance(value, (int, float))",
    expected: "a number",
  },
  { name: "structure_bool", type: "bool", invalid: "not isinstance(value, bool)", expected: "a boolean" },
];

const PARSED_MODELS = new WeakMap<Program, Set<Model>>();

const UNSTRUCTURED_MODELS = new WeakMap<Program, Set<Model>>();

export async function $onEmit(context: EmitContext): Promise<void> {
  const { program } = context;
  checkParseError(program);
  const modules = collect({ program, imports: new Map(), module: "" });
  const files = [...modules].map(([module, declarations]) => ({
    path: resolvePath(context.emitterOutputDir, "spec", ...modulePath(module), "__init__.py"),
    content: render({ program, imports: new Map(), module }, declarations),
  }));
  const tools = [...modules.values()].flatMap((declarations) => declarations.interfaces);
  if (tools.length) {
    if (modules.has(TOOL_MODULE)) {
      reportDiagnostic(program, { code: "duplicate-module", format: { name: TOOL_MODULE }, target: tools[0] });
    }
    files.push({
      path: resolvePath(context.emitterOutputDir, "spec", ...modulePath(TOOL_MODULE), "__init__.py"),
      content: renderTools({ program, imports: new Map(), module: TOOL_MODULE }, tools),
    });
  }
  const runtime: { file: string; blocks: (ctx: Context) => string[] }[] = [
    ...(parsedModels(program).size ? [{ file: CATTRS_FILE, blocks: renderParseRuntime }] : []),
    ...(tools.length ? [{ file: TOOL_FILE, blocks: (ctx: Context) => [renderBaseTool(ctx)] }] : []),
  ];
  if (getParseError(program) !== undefined && runtime.length) {
    if (modules.has(RUNTIME_MODULE)) {
      reportDiagnostic(program, {
        code: "duplicate-module",
        format: { name: RUNTIME_MODULE },
        target: tools[0] ?? [...parsedModels(program)][0],
      });
    }
    files.push(
      {
        path: resolvePath(context.emitterOutputDir, "spec", ...modulePath(RUNTIME_MODULE), "__init__.py"),
        content: renderFile({ program, imports: new Map(), module: RUNTIME_MODULE }, []),
      },
      ...runtime.map(({ file, blocks }) => {
        const ctx: Context = { program, imports: new Map(), module: RUNTIME_MODULE };
        return {
          path: resolvePath(context.emitterOutputDir, "spec", ...modulePath(RUNTIME_MODULE), `${file}.py`),
          content: renderFile(ctx, blocks(ctx)),
        };
      }),
    );
  }
  if (program.hasError()) return;
  for (const file of files) await emitFile(program, file);
}

function render(ctx: Context, { enums, unions, models, scalars, interfaces }: Declarations): string {
  const blocks = [
    ...enums.map((type) => renderEnum(ctx, type.name, getDoc(ctx.program, type), enumMembers(ctx, type), enumBases(ctx, type))),
    ...unions.map((union) => renderUnion(ctx, union)),
    ...scalars.map((scalar) => renderScalar(ctx, scalar)),
    ...orderModels(models).flatMap((model) => [
      ...renderFieldEnum(ctx, model),
      ...renderConverterFactory(ctx, model),
      renderModel(ctx, model),
    ]),
    ...interfaces.flatMap((type) => renderInterface(ctx, type)),
  ];
  return renderFile(ctx, blocks);
}

function renderFile(ctx: Context, blocks: string[]): string {
  const preamble = [GENERATED_HEADER, renderImports(ctx)].filter(Boolean).join("\n\n");
  return [preamble, ...blocks].filter(Boolean).join("\n\n\n") + "\n";
}

function importRuntime(ctx: Context, file: string, name: string): void {
  addImport(ctx, relativeImport(ctx, `${RUNTIME_MODULE}.${file}`), name);
}

function renderBaseTool(ctx: Context): string {
  addImport(ctx, "abc", "ABC");
  addImport(ctx, "abc", "abstractmethod");
  addImport(ctx, "enum", "StrEnum");
  addImport(ctx, "typing", "Any");
  addImport(ctx, "typing", "ClassVar");
  addImport(ctx, "typing", "Self");
  return renderClass(`class ${BASE_TOOL}[Op: StrEnum, Result](ABC):`, [
    `    ${ERRORS}: ClassVar[tuple[type[Exception], ...]]`,
    "",
    "    @staticmethod",
    "    @abstractmethod",
    `    def ${OPS}() -> type[Op]: ...`,
    "",
    "    @staticmethod",
    "    @abstractmethod",
    "    def message_schema() -> list[dict[str, Any]]: ...",
    "",
    "    @abstractmethod",
    "    def dispatch(self: Self, op: Op, data: dict[str, object]) -> Result: ...",
    "",
    "    @abstractmethod",
    `    def ${CALL}(self: Self, name: str, data: dict[str, object]) -> dict[str, object]: ...`,
  ]);
}

function relativeImport(ctx: Context, module: string): string {
  const from = modulePath(ctx.module);
  const to = modulePath(module);
  let shared = 0;
  while (shared < from.length && shared < to.length && from[shared] === to[shared]) shared++;
  return ".".repeat(from.length - shared + 1) + to.slice(shared).join(".");
}

function collect(ctx: Context): Map<string, Declarations> {
  const modules = new Map<string, Declarations>([["", emptyDeclarations()]]);
  const names = new Map<string, Set<string>>();
  for (const [path, script] of ctx.program.sourceFiles) {
    if (
      path === entryFile(ctx.program) ||
      ctx.program.getSourceFileLocationContext(script.file).type !== "project" ||
      !isOwnFile(ctx.program, path)
    ) {
      continue;
    }
    for (const segment of modulePath(ownModule(ctx.program, path))) checkIdentifier(ctx, segment, script);
  }
  const declare = (type: Enum | Union | Model | Scalar | Interface): Declarations | undefined => {
    if (
      !isNamed(type) ||
      !type.namespace ||
      inTypeSpecNamespace(type.namespace) ||
      isTemplateInstance(type) ||
      !isOwnFile(ctx.program, getSourceLocation(type).file.path)
    ) {
      return undefined;
    }
    const module = sourceOf(ctx.program, type).module;
    const seen = names.get(module) ?? new Set<string>();
    if (seen.has(type.name)) {
      reportDiagnostic(ctx.program, { code: "duplicate-name", format: { name: type.name }, target: type });
    }
    seen.add(type.name);
    names.set(module, seen);
    checkIdentifier(ctx, type.name, type);
    const declarations = modules.get(module) ?? emptyDeclarations();
    modules.set(module, declarations);
    return declarations;
  };
  navigateTypesInNamespace(
    ctx.program.getGlobalNamespaceType(),
    {
      enum: (type) => {
        if (getPythonType(ctx.program, type) === undefined) declare(type)?.enums.push(type);
      },
      union: (type) => {
        if (isNamed(type)) declare(type)?.unions.push(type);
      },
      model: (type) => {
        if (!isArrayModelType(type) && !isRecordModelType(type) && getPythonType(ctx.program, type) === undefined) {
          declare(type)?.models.push(type);
        }
      },
      scalar: (type) => {
        if (getPythonType(ctx.program, type) === undefined) declare(type)?.scalars.push(type);
      },
      interface: (type) => {
        if (!isTemplateDeclaration(type)) declare(type)?.interfaces.push(type);
      },
    },
    { includeTemplateDeclaration: true },
  );
  for (const module of [...modules.keys()]) {
    const segments = modulePath(module);
    for (let length = 1; length < segments.length; length++) {
      const ancestor = segments.slice(0, length).join(".");
      if (!modules.has(ancestor)) modules.set(ancestor, emptyDeclarations());
    }
  }
  return modules;
}

export function entryFile(program: Program): string | undefined {
  for (const [path, script] of program.sourceFiles) {
    if (program.getSourceFileLocationContext(script.file).type === "project") return path;
  }
  return undefined;
}

export function moduleName(root: string, path: string): string {
  return getRelativePathFromDirectory(root, path, false).replace(/\.tsp$/, "").split("/").join(".");
}

function modulePath(module: string): string[] {
  return module ? module.split(".") : [];
}

function ownModule(program: Program, path: string): string {
  const entry = entryFile(program);
  return entry === undefined || path === entry ? "" : moduleName(getDirectoryPath(entry), path);
}

function emptyDeclarations(): Declarations {
  return { enums: [], unions: [], models: [], scalars: [], interfaces: [] };
}

function isOwnFile(program: Program, path: string): boolean {
  const script = program.sourceFiles.get(path);
  return script !== undefined && program.getSourceFileLocationContext(script.file).type === "project";
}

export function sourceOf(program: Program, type: Type): Source {
  const path = getSourceLocation(type).file.path;
  if (isOwnFile(program, path)) return { module: ownModule(program, path), external: false };
  const root = packageRoot(path);
  const python = root === undefined ? undefined : pythonModule(joinPaths(root, "pyproject.toml"));
  if (root === undefined || python === undefined) {
    reportDiagnostic(program, { code: "missing-python-module", format: { path }, target: type });
    return { module: moduleName(getDirectoryPath(path), path), external: true };
  }
  const spec = path === joinPaths(root, "spec", "main.tsp") ? "" : `.${moduleName(joinPaths(root, "spec"), path)}`;
  return { module: `${python}.spec${spec}`, external: true };
}

function packageRoot(path: string): string | undefined {
  for (let dir = getDirectoryPath(path); ; dir = getDirectoryPath(dir)) {
    if (existsSync(joinPaths(dir, "pyproject.toml"))) return dir;
    if (getDirectoryPath(dir) === dir) return undefined;
  }
}

function pythonModule(pyproject: string): string | undefined {
  const text = readFileSync(pyproject, "utf8");
  const section = /^\[project\][^\S\n]*\n((?:(?!\[)[^\n]*\n?)*)/m.exec(text);
  return section ? /^name\s*=\s*"([^"]+)"/m.exec(section[1])?.[1].replace(/[-.]/g, "_") : undefined;
}

export function named(ctx: Context, type: Type, name: string): string {
  const source = sourceOf(ctx.program, type);
  if (source.external) addImport(ctx, source.module, name);
  else if (source.module !== ctx.module) addImport(ctx, relativeImport(ctx, source.module), name);
  return name;
}

export function importPython(ctx: Context, python: string): string {
  const dot = python.lastIndexOf(".");
  if (python.slice(0, dot) !== "builtins") addImport(ctx, python.slice(0, dot), python.slice(dot + 1));
  return python.slice(dot + 1);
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

function fieldEnum(model: Model): string {
  return `${model.name}Field`;
}

function renderFieldEnum(ctx: Context, model: Model): string[] {
  const fields = [...model.properties.values()];
  if (!fields.length) return [];
  return [
    renderEnum(
      ctx,
      fieldEnum(model),
      undefined,
      fields.map((property) => ({
        name: constantName(property.name),
        value: property.name,
        doc: getDoc(ctx.program, property),
        target: property,
      })),
      [],
    ),
  ];
}

function renderFieldAccess(ctx: Context, model: Model): string[] {
  if (!model.properties.size) return [];
  const access = importPython(ctx, ACCESS_TYPE);
  const entries = effectFields(ctx.program, model).map(
    ({ property, effect }) =>
      `            ${fieldEnum(model)}.${constantName(property.name)}: ${pyLiteral(ctx, effect)},`,
  );
  return [
    "",
    "    @staticmethod",
    `    def access() -> dict[${fieldEnum(model)}, ${access}]:`,
    ...(entries.length ? ["        return {", ...entries, "        }"] : ["        return {}"]),
  ];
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
    ...renderConverter(ctx, model),
    ...renderBounds(ctx, model),
    ...(template === undefined ? [] : renderPrint(ctx, model, template)),
    ...renderFieldAccess(ctx, model),
    ...renderParse(ctx, model),
    ...renderUnstructure(ctx, model),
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

function checkParseError(program: Program): void {
  const [error, ...duplicates] = getParseErrors(program);
  if (error === undefined) return;
  const errors = error.properties.get("errors")?.type;
  const isStrings =
    errors?.kind === "Model" &&
    isArrayModelType(errors) &&
    errors.indexer.value.kind === "Scalar" &&
    errors.indexer.value.name === "string";
  if (!isErrorModel(program, error) || !isStrings) {
    reportDiagnostic(program, { code: "invalid-parse-error", format: { name: error.name }, target: error });
  }
  for (const duplicate of duplicates) {
    reportDiagnostic(program, {
      code: "invalid-parse-error",
      messageId: "duplicate",
      format: { name: duplicate.name },
      target: duplicate,
    });
  }
}

function spreadInput(operation: Operation): Model | undefined {
  const spreads = operation.parameters.sourceModels.filter((source) => source.usage === "spread");
  return spreads.length === 1 ? spreads[0].model : undefined;
}

function isParsedModel(program: Program, type: Type): type is Model {
  return (
    type.kind === "Model" &&
    Boolean(type.name) &&
    !isArrayModelType(type) &&
    !isRecordModelType(type) &&
    !isTemplateInstance(type) &&
    getPythonType(program, type) === undefined
  );
}

function parsedModels(program: Program): Set<Model> {
  const cached = PARSED_MODELS.get(program);
  if (cached) return cached;
  const models = new Set<Model>();
  const visit = (model: Model): void => {
    if (models.has(model)) return;
    models.add(model);
    for (const property of allProperties(model)) {
      if (isParsedModel(program, property.type)) visit(property.type);
    }
  };
  navigateTypesInNamespace(program.getGlobalNamespaceType(), {
    interface: (type) => {
      if (isTemplateDeclaration(type)) return;
      for (const operation of type.operations.values()) {
        const input = spreadInput(operation);
        if (input && isParsedModel(program, input)) visit(input);
      }
    },
  });
  PARSED_MODELS.set(program, models);
  return models;
}

function returnVariants(operation: Operation): Type[] {
  return operation.returnType.kind === "Union"
    ? [...operation.returnType.variants.values()].map((variant) => variant.type)
    : [operation.returnType];
}

function unstructuredModels(program: Program): Set<Model> {
  const cached = UNSTRUCTURED_MODELS.get(program);
  if (cached) return cached;
  const models = new Set<Model>();
  const visit = (type: Type): void => {
    const model = type.kind === "Model" && isArrayModelType(type) ? type.indexer.value : type;
    if (!isParsedModel(program, model) || models.has(model)) return;
    models.add(model);
    for (const property of allProperties(model)) visit(property.type);
    for (const derived of model.derivedModels) visit(derived);
  };
  const error = getParseError(program);
  navigateTypesInNamespace(program.getGlobalNamespaceType(), {
    interface: (type) => {
      if (isTemplateDeclaration(type)) return;
      for (const operation of type.operations.values()) {
        for (const variant of returnVariants(operation)) visit(variant);
        if (error) visit(error);
      }
    },
  });
  UNSTRUCTURED_MODELS.set(program, models);
  return models;
}

function stringScalars(program: Program, models: Set<Model>): string[] {
  const types = new Set<string>();
  for (const model of models) {
    for (const { type } of allProperties(model)) {
      const scalar = type.kind === "Model" && isArrayModelType(type) ? type.indexer.value : type;
      if (scalar.kind !== "Scalar") continue;
      const python = getPythonType(program, scalar);
      if (python === undefined) continue;
      for (let base: Scalar | undefined = scalar; base; base = base.baseScalar) {
        if (base.name === "string") types.add(python);
      }
    }
  }
  return [...types].sort();
}

function leafTypes(type: Type): Type[] {
  if (type.kind === "Model" && isArrayModelType(type)) return leafTypes(type.indexer.value);
  if (type.kind === "Union") return [...type.variants.values()].flatMap((variant) => leafTypes(variant.type));
  return [type];
}

function reachableModels(program: Program, models: Model[]): Set<Model> {
  const reached = new Set<Model>();
  const visit = (type: Type): void => {
    for (const leaf of leafTypes(type)) {
      if (!isParsedModel(program, leaf) || reached.has(leaf)) continue;
      reached.add(leaf);
      for (const property of allProperties(leaf)) visit(property.type);
    }
  };
  models.forEach(visit);
  return reached;
}

function primitiveHooks(program: Program, models: Set<Model>): typeof PARSE_HOOKS {
  const types = new Set<string>(stringScalars(program, models).length ? ["str"] : []);
  for (const model of models) {
    for (const property of allProperties(model)) {
      for (const leaf of leafTypes(property.type)) {
        if (leaf.kind !== "Scalar" || getPythonType(program, leaf) !== undefined) continue;
        for (let scalar: Scalar | undefined = leaf; scalar; scalar = scalar.baseScalar) {
          if (scalar.name in SCALARS) {
            types.add(SCALARS[scalar.name]);
            break;
          }
        }
      }
    }
  }
  return PARSE_HOOKS.filter((hook) => types.has(hook.type));
}

function hasList(models: Set<Model>): boolean {
  return [...models].some((model) =>
    allProperties(model).some(({ type }) => type.kind === "Model" && isArrayModelType(type)),
  );
}

function renderParseRuntime(ctx: Context): string[] {
  const reached = reachableModels(ctx.program, [...parsedModels(ctx.program)]);
  const list = hasList(reached);
  addImport(ctx, "cattrs.v", "format_exception");
  if (list) {
    addImport(ctx, "collections.abc", "Callable");
    addImport(ctx, "typing", "Any");
    addImport(ctx, "cattrs", "Converter");
    addImport(ctx, "cattrs.cols", "list_structure_factory");
  }
  const hook = "Callable[[Any, Any], list[Any]]";
  return [
    ...primitiveHooks(ctx.program, reached).map(({ name, type, invalid, expected }) =>
      [
        `def ${name}(value: object, kind: type[${type}]) -> ${type}:`,
        `    if ${invalid}:`,
        `        raise TypeError("must be ${expected}")`,
        "    return value",
      ].join("\n"),
    ),
    ...(list
      ? [
          [
            `def ${STRUCTURE_LIST}(kind: Any, converter: Converter) -> ${hook}:`,
            `    structure: ${hook} = list_structure_factory(kind, converter)`,
            "",
            "    def checked(value: object, kind: Any) -> list[Any]:",
            "        if not isinstance(value, list):",
            '            raise TypeError("must be a list")',
            "        return structure(value, kind)",
            "",
            "    return checked",
          ].join("\n"),
        ]
      : []),
    [
      `def ${DESCRIBE}(error: BaseException, kind: type | None) -> str:`,
      "    if isinstance(error, (TypeError, ValueError)) and error.args:",
      "        return str(error)",
      "    if isinstance(error, AttributeError):",
      '        return "must be an object"',
      "    return format_exception(error, kind)",
    ].join("\n"),
  ];
}

function converterFactory(model: Model): string {
  return `build_${constantName(model.name).toLowerCase()}_converter`;
}

function renderConverterFactory(ctx: Context, model: Model): string[] {
  const parsed = parsedModels(ctx.program).has(model);
  const unstructured = unstructuredModels(ctx.program).has(model);
  if (getParseError(ctx.program) === undefined || !(parsed || unstructured)) return [];
  addImport(ctx, "cattrs", "Converter");
  const reached = reachableModels(ctx.program, [model]);
  const strings = stringScalars(ctx.program, reached);
  const hooks = parsed ? primitiveHooks(ctx.program, reached) : [];
  const list = parsed && hasList(reached);
  for (const { name } of hooks) importRuntime(ctx, CATTRS_FILE, name);
  if (list) {
    addImport(ctx, "typing", "get_origin");
    importRuntime(ctx, CATTRS_FILE, STRUCTURE_LIST);
  }
  return [
    [
      `def ${converterFactory(model)}() -> Converter:`,
      "    built: Converter = Converter(forbid_extra_keys=True)",
      ...(parsed
        ? [
            ...hooks.map(({ name, type }) => `    built.register_structure_hook(${type}, ${name})`),
            ...strings.map((python) => {
              const name = importPython(ctx, python);
              return `    built.register_structure_hook(${name}, lambda value, kind: ${name}(structure_str(value, str)))`;
            }),
          ]
        : []),
      ...(unstructured
        ? strings.map((python) => `    built.register_unstructure_hook(${importPython(ctx, python)}, str)`)
        : []),
      ...(list
        ? [`    built.register_structure_hook_factory(lambda kind: get_origin(kind) is list, ${STRUCTURE_LIST})`]
        : []),
      "    return built",
    ].join("\n"),
  ];
}

function renderConverter(ctx: Context, model: Model): string[] {
  const converted = parsedModels(ctx.program).has(model) || unstructuredModels(ctx.program).has(model);
  if (getParseError(ctx.program) === undefined || !converted) return [];
  addImport(ctx, "typing", "ClassVar");
  addImport(ctx, "cattrs", "Converter");
  return [`    ${CONVERTER}: ClassVar[Converter] = ${converterFactory(model)}()`];
}

function renderParse(ctx: Context, model: Model): string[] {
  const error = getParseError(ctx.program);
  if (error === undefined || !parsedModels(ctx.program).has(model)) return [];
  addImport(ctx, "typing", "Self");
  addImport(ctx, "cattrs", "BaseValidationError");
  addImport(ctx, "cattrs", "transform_error");
  importRuntime(ctx, CATTRS_FILE, DESCRIBE);
  const raise = named(ctx, error, error.name);
  return [
    "",
    "    @classmethod",
    "    def parse(cls, data: dict[str, object]) -> Self:",
    "        try:",
    `            return cls.${CONVERTER}.structure(data, cls)`,
    "        except BaseValidationError as error:",
    `            raise ${raise}(errors=transform_error(error, format_exception=${DESCRIBE})) from None`,
  ];
}

function renderUnstructure(ctx: Context, model: Model): string[] {
  const models = unstructuredModels(ctx.program);
  const inherited = model.baseModel !== undefined && models.has(model.baseModel);
  if (getParseError(ctx.program) === undefined || !models.has(model) || inherited) return [];
  addImport(ctx, "typing", "Self");
  addImport(ctx, "typing", "cast");
  return [
    "",
    "    def unstructure(self: Self) -> dict[str, object]:",
    `        return cast(dict[str, object], self.${CONVERTER}.unstructure(self))`,
  ];
}

function renderBounds(ctx: Context, model: Model): string[] {
  const bounded = (type: Model): ModelProperty[] =>
    [...type.properties.values()].filter(
      (property) =>
        getMinValue(ctx.program, property) !== undefined || getMaxValue(ctx.program, property) !== undefined,
    );
  const checks = bounded(model).flatMap((property) => {
    const { name } = property;
    const guard = property.optional && !property.defaultValue ? `self.${name} is not None and ` : "";
    const min = getMinValue(ctx.program, property);
    const max = getMaxValue(ctx.program, property);
    return [
      ...(min === undefined
        ? []
        : [`        if ${guard}self.${name} < ${min}:`, `            raise ValueError("${name} must be at least ${min}")`]),
      ...(max === undefined
        ? []
        : [`        if ${guard}self.${name} > ${max}:`, `            raise ValueError("${name} must be at most ${max}")`]),
    ];
  });
  if (!checks.length) return [];
  let inherited = false;
  for (let base = model.baseModel; base && !inherited; base = base.baseModel) inherited = bounded(base).length > 0;
  addImport(ctx, "typing", "Self");
  if (inherited) addImport(ctx, "typing", "override");
  return [
    "",
    ...(inherited ? ["    @override"] : []),
    "    def __post_init__(self: Self) -> None:",
    ...(inherited ? ["        super().__post_init__()"] : []),
    ...checks,
  ];
}

function renderInterface(ctx: Context, type: Interface): string[] {
  addImport(ctx, "abc", "abstractmethod");
  addImport(ctx, "typing", "Self");
  const specs = [...type.operations.values()].flatMap((operation) => operationSpec(ctx, operation) ?? []);
  const based = specs.length > 0 && getParseError(ctx.program) !== undefined;
  if (based) {
    importRuntime(ctx, TOOL_FILE, BASE_TOOL);
    addImport(ctx, "typing", "override");
  } else addImport(ctx, "abc", "ABC");
  const base = based ? `${BASE_TOOL}[${opEnum(type)}, ${outputUnion(ctx, specs)}]` : "ABC";
  const checked = specs.filter((spec) => spec.fields.length > 0);
  const sandbox = checked.length ? importPython(ctx, SANDBOX_TYPE) : undefined;
  const body = [
    ...docLines(getDoc(ctx.program, type)),
    ...renderErrors(ctx, specs),
    ...(sandbox
      ? [
          "",
          `    def __init__(self: Self, ${SANDBOX_ATTRIBUTE}: ${sandbox}) -> None:`,
          `        self.${SANDBOX_ATTRIBUTE}: ${sandbox} = ${SANDBOX_ATTRIBUTE}`,
        ]
      : []),
    ...(specs.length ? renderOpAccess(ctx, type, specs) : []),
    ...(based
      ? [
          "",
          "    @staticmethod",
          "    @override",
          `    def ${OPS}() -> type[${opEnum(type)}]:`,
          `        return ${opEnum(type)}`,
        ]
      : []),
    ...renderMessageSchema(ctx, specs, based),
    ...(checked.length
      ? [
          "",
          "    def __init_subclass__(cls: type[Self], **kwargs: object) -> None:",
          "        super().__init_subclass__(**kwargs)",
          ...checked.flatMap(({ operation: { name } }) => [
            `        if "${name}" in cls.__dict__ and not getattr(cls.__dict__["${name}"], "__isabstractmethod__", False):`,
            `            setattr(cls, "${name}", check_${name}(cls.__dict__["${name}"]))`,
          ]),
        ]
      : []),
    ...specs.flatMap((spec) => {
      checkIdentifier(ctx, spec.operation.name, spec.operation);
      if (getParseError(ctx.program) === undefined) {
        reportDiagnostic(ctx.program, {
          code: "missing-parse-error",
          format: { name: spec.operation.name },
          target: spec.operation,
        });
      }
      const doc = docLines(getDoc(ctx.program, spec.operation), "        ");
      return [
        "",
        "    @abstractmethod",
        `    def ${spec.operation.name}(self: Self, arguments: ${pyType(ctx, spec.input)}) -> ${pyType(ctx, spec.output)}:`,
        ...(doc.length ? doc : ["        ..."]),
      ];
    }),
    ...renderDispatch(ctx, type, specs),
    ...renderCall(ctx, type, specs),
  ];
  return [
    ...(specs.length ? [renderOperations(ctx, type, specs)] : []),
    renderClass(`class ${type.name}(${base}):`, body),
    ...checked.map((spec) => renderCheck(ctx, type, spec)),
  ];
}

function renderErrors(ctx: Context, specs: OperationSpec[]): string[] {
  const parseError = getParseError(ctx.program);
  if (!specs.length || parseError === undefined) return [];
  addImport(ctx, "typing", "ClassVar");
  const raised = specs.flatMap((spec) =>
    returnVariants(spec.operation).filter((variant) => isErrorModel(ctx.program, variant)),
  );
  const errors = [...new Set([...raised, parseError])].map((error) => pyType(ctx, error));
  return ["", `    ${ERRORS}: ClassVar[tuple[type[Exception], ...]] = (${errors.map((error) => `${error},`).join(" ")})`];
}

function renderDispatch(ctx: Context, type: Interface, specs: OperationSpec[]): string[] {
  if (!specs.length || getParseError(ctx.program) === undefined) return [];
  return [
    "",
    "    @override",
    `    def dispatch(self: Self, op: ${opEnum(type)}, data: dict[str, object]) -> ${outputUnion(ctx, specs)}:`,
    "        match op:",
    ...specs.flatMap((spec) => [
      `            case ${opEnum(type)}.${constantName(spec.operation.name)}:`,
      `                return self.${spec.operation.name}(${pyType(ctx, spec.input)}.parse(data))`,
    ]),
  ];
}

function renderCall(ctx: Context, type: Interface, specs: OperationSpec[]): string[] {
  if (!specs.length || getParseError(ctx.program) === undefined) return [];
  return [
    "",
    "    @override",
    `    def ${CALL}(self: Self, name: str, data: dict[str, object]) -> dict[str, object]:`,
    `        return self.dispatch(${opEnum(type)}(name), data).unstructure()`,
  ];
}

function outputUnion(ctx: Context, specs: OperationSpec[]): string {
  return [...new Set(specs.map((spec) => pyType(ctx, spec.output)))].join(" | ");
}

function renderMessageSchema(ctx: Context, specs: OperationSpec[], based: boolean): string[] {
  addImport(ctx, "typing", "Any");
  const tools = specs.map(({ operation, input }) => toolDefinition(ctx.program, operation, input));
  return [
    "",
    "    @staticmethod",
    ...(based ? ["    @override"] : []),
    "    def message_schema() -> list[dict[str, Any]]:",
    `        return ${pyData(tools, "        ")}`,
  ];
}

function pyData(value: unknown, indent: string): string {
  const inner = `${indent}    `;
  if (Array.isArray(value)) {
    if (!value.length) return "[]";
    return `[\n${value.map((item) => `${inner}${pyData(item, inner)},\n`).join("")}${indent}]`;
  }
  if (typeof value === "object" && value !== null) {
    const entries = Object.entries(value).filter(([, item]) => item !== undefined);
    if (!entries.length) return "{}";
    return `{\n${entries.map(([key, item]) => `${inner}${pyPrimitive(key)}: ${pyData(item, inner)},\n`).join("")}${indent}}`;
  }
  return value === null ? "None" : pyPrimitive(value as string | number | boolean);
}

function opEnum(type: Interface): string {
  return `${type.name}Op`;
}

function renderOperations(ctx: Context, type: Interface, specs: OperationSpec[]): string {
  return renderEnum(
    ctx,
    opEnum(type),
    undefined,
    specs.map((spec) => ({
      name: constantName(spec.operation.name),
      value: spec.operation.name,
      doc: getDoc(ctx.program, spec.operation),
      target: spec.operation,
    })),
    [],
  );
}

function renderTools(ctx: Context, interfaces: Interface[]): string {
  addImport(ctx, "enum", "Enum");
  const seen = new Set<string>();
  const body = interfaces.flatMap((type) => {
    const name = constantName(type.name);
    if (seen.has(name)) reportDiagnostic(ctx.program, { code: "duplicate-name", format: { name }, target: type });
    seen.add(name);
    return [`    ${name} = ${named(ctx, type, type.name)}`, ...docLines(getDoc(ctx.program, type))];
  });
  return renderFile(ctx, [renderClass(`class ${TOOL_ENUM}(Enum):`, body)]);
}

function isGlob(program: Program, property: ModelProperty): boolean {
  const type = property.type;
  return type.kind === "Scalar" && getPythonType(program, type) === GLOB_TYPE;
}

function renderOpAccess(ctx: Context, type: Interface, specs: OperationSpec[]): string[] {
  const access = importPython(ctx, ACCESS_TYPE);
  const fieldAccess = specs.map((spec) => `dict[${named(ctx, spec.input, fieldEnum(spec.input))}, ${access}]`);
  return [
    "",
    "    @staticmethod",
    `    def access() -> dict[${opEnum(type)}, ${[...new Set(fieldAccess)].join(" | ")}]:`,
    "        return {",
    ...specs.map(
      (spec) => `            ${opEnum(type)}.${constantName(spec.operation.name)}: ${pyType(ctx, spec.input)}.access(),`,
    ),
    "        }",
  ];
}

function effectFields(program: Program, model: Model): FieldSpec[] {
  return [...model.properties.values()].flatMap((property) => {
    const effect = getEffect(program, property);
    return effect === undefined ? [] : [{ property, effect }];
  });
}

function renderCheck(ctx: Context, type: Interface, spec: OperationSpec): string {
  addImport(ctx, "collections.abc", "Callable");
  addImport(ctx, "functools", "wraps");
  const { name } = spec.operation;
  const input = pyType(ctx, spec.input);
  const output = pyType(ctx, spec.output);
  const signature = `Callable[[${type.name}, ${input}], ${output}]`;
  const replaced = spec.fields.map(({ property, effect }) => {
    const call = `self.${SANDBOX_ATTRIBUTE}.check(arguments.${property.name}, ${pyLiteral(ctx, effect)})`;
    return property.optional && !property.defaultValue
      ? `${property.name}=None if arguments.${property.name} is None else ${call}`
      : `${property.name}=${call}`;
  });
  addImport(ctx, "dataclasses", "replace");
  return [
    `def check_${name}(${name}: ${signature}) -> ${signature}:`,
    `    @wraps(${name})`,
    `    def checked(self: ${type.name}, arguments: ${input}) -> ${output}:`,
    `        resolved: ${input} = replace(arguments, ${replaced.join(", ")})`,
    `        return ${name}(self, resolved)`,
    "",
    "    return checked",
  ].join("\n");
}

function operationSpec(ctx: Context, operation: Operation): OperationSpec | undefined {
  const input = spreadInput(operation);
  const outputs = returnVariants(operation).filter((variant) => !isErrorModel(ctx.program, variant));
  if (!input?.name || input.properties.size !== operation.parameters.properties.size || outputs.length !== 1) {
    reportDiagnostic(ctx.program, { code: "unsupported-operation", format: { name: operation.name }, target: operation });
    return undefined;
  }
  const fields = [...input.properties.values()].flatMap((property) => {
    const effect = getEffect(ctx.program, property);
    return effect === undefined || isGlob(ctx.program, property) ? [] : [{ property, effect }];
  });
  return { operation, input, output: outputs[0], fields };
}

function renderPrint(ctx: Context, model: Model, template: string): string[] {
  addImport(ctx, "typing", "Self");
  addImport(ctx, "typing", "override");
  const formatted = [...template.matchAll(PRINT_TOKENS)].some(([, name]) => name !== undefined);
  const text = pyPrimitive(template).replace(PRINT_TOKENS, (token: string, name?: string) => {
    if (name === undefined) return formatted ? token : token[0];
    const type = model.properties.get(name)?.type;
    return type?.kind === "Model" && isArrayModelType(type)
      ? `{', '.join(str(item) for item in self.${name})}`
      : `{self.${name}}`;
  });
  return ["", "    @override", "    def __str__(self: Self) -> str:", `        return ${formatted ? "f" : ""}${text}`];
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

export function renderUnion(ctx: Context, union: Union & { name: string }): string {
  const doc = getDoc(ctx.program, union);
  const name = `${union.name}${typeParameters(ctx, union)}`;
  if (union.variants.size === 0) return renderClass(`class ${name}:`, docLines(doc));
  const members = unionEnumMembers(ctx, union);
  if (members) return renderEnum(ctx, union.name, doc, members, []);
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

export function renderEnum(ctx: Context, name: string, doc: string | undefined, members: EnumMemberSpec[], bases: string[]): string {
  const inferred = members.every((m) => typeof m.value === "string")
    ? "StrEnum"
    : members.every((m) => Number.isInteger(m.value))
      ? "IntEnum"
      : "Enum";
  if (!bases.length) addImport(ctx, "enum", inferred);
  const body = [
    ...docLines(doc),
    ...members.flatMap((m) => {
      checkIdentifier(ctx, m.name, m.target);
      return [`    ${m.name} = ${pyPrimitive(m.value)}`, ...docLines(m.doc)];
    }),
  ];
  return renderClass(`class ${name}(${bases.length ? bases.join(", ") : inferred}):`, body);
}

export function enumMembers(ctx: Context, type: Enum): EnumMemberSpec[] {
  return [...type.members.values()].map((member) => ({
    name: constantName(member.name),
    value: member.value ?? member.name,
    doc: getDoc(ctx.program, member),
    target: member,
  }));
}

export function enumBases(ctx: Context, type: Enum): string[] {
  return (type.node?.members ?? []).flatMap((member) => {
    if (!("target" in member)) return [];
    const target = ctx.program.checker.getTypeForNode(member.target);
    return target.kind === "Enum" && getPythonType(ctx.program, target) !== undefined ? [enumName(ctx, target)] : [];
  });
}

export function unionEnumMembers(ctx: Context, union: Union): EnumMemberSpec[] | undefined {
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
      if (python !== undefined) return importPython(ctx, python);
      if (!type.namespace || !isStdNamespace(type.namespace)) return named(ctx, type, type.name);
      for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
        if (scalar.name in SCALARS) return importScalar(ctx, SCALARS[scalar.name]);
      }
      break;
    }
    case "Model": {
      const python = getPythonType(ctx.program, type);
      if (python !== undefined) return importPython(ctx, python);
      if (isArrayModelType(type)) return `list[${pyType(ctx, type.indexer.value)}]`;
      if (isRecordModelType(type)) return `dict[str, ${pyType(ctx, type.indexer.value)}]`;
      if (!type.name) return anonymous(ctx, type);
      if (!isTemplateInstance(type)) return named(ctx, type, type.name);
      if (type.namespace && !inTypeSpecNamespace(type.namespace)) {
        return pyInstance(ctx, named(ctx, type, type.name), type.templateMapper);
      }
      break;
    }
    case "TemplateParameter":
      return getTypeName(type);
    case "Enum":
      return enumName(ctx, type);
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
    ? `${enumName(ctx, type.enum)}.${constantName(type.name)}`
    : pyPrimitive(type.value);
}

export function enumName(ctx: Context, type: Enum): string {
  const python = getPythonType(ctx.program, type);
  return python === undefined ? named(ctx, type, type.name) : importPython(ctx, python);
}

export function pyPrimitive(value: string | number | boolean): string {
  if (typeof value === "string") return JSON.stringify(value);
  if (typeof value === "boolean") return value ? "True" : "False";
  return String(value);
}

function importScalar(ctx: Context, python: string): string {
  if (python === "Decimal") addImport(ctx, "decimal", "Decimal");
  if (python.startsWith("datetime.")) addImport(ctx, "datetime");
  return python;
}

export function constantName(name: string): string {
  return name
    .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
    .replace(/[^A-Za-z0-9]+/g, "_")
    .toUpperCase();
}

export function docLines(doc: string | undefined, indent = "    "): string[] {
  if (!doc) return [];
  let text = doc.replaceAll("\\", "\\\\").replaceAll('"""', '\\"""');
  if (text.endsWith('"')) text = `${text.slice(0, -1)}\\"`;
  const lines = text.split("\n").map((line, i) => (i && line ? `${indent}${line}` : line));
  return [`${indent}"""${lines.join("\n")}"""`];
}
