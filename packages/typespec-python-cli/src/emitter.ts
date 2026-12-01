import {
  emitFile,
  getDoc,
  getMinItems,
  getSourceLocation,
  getTypeName,
  resolvePath,
  type EmitContext,
  type Enum,
  type EnumMember,
  type Model,
  type ModelProperty,
  type Program,
  type Scalar,
  type Type,
  type Union,
} from "@typespec/compiler";
import {
  addImport,
  checkIdentifier,
  constantName,
  docLines,
  entryFile,
  enumBases,
  enumMembers,
  enumName,
  getEffect,
  getPythonType,
  importPython,
  moduleName,
  named,
  pyPrimitive,
  renderEnum,
  renderImports,
  renderUnion,
  sourceOf,
  unionEnumMembers,
  type Context,
  type EnumMemberSpec,
} from "typespec-python-models";
import { getCommand, getLongNames, getShortNames, getSwitch, getUnless, isOption } from "./decorators.js";
import { $lib, reportDiagnostic } from "./lib.js";
import { allProperties, elementType, isArray } from "./validate.js";

type Kind = "text" | "call";

type Enumeration = Enum | (Union & { name: string });

interface Element {
  python: string;
  kind: Kind;
  members?: EnumMemberSpec[];
}

interface Module {
  models: Model[];
  enumerations: Set<Enumeration>;
}

interface Field extends Element {
  property: ModelProperty;
  option: boolean;
  long: string[];
  short: string[];
  repeated: boolean;
  fallback: string | undefined;
}

interface FieldEffect {
  field: Field;
  effect: EnumMember;
}

const SCALARS: Record<string, Element> = {
  string: { python: "str", kind: "text" },
  boolean: { python: "bool", kind: "call" },
  integer: { python: "int", kind: "call" },
  float: { python: "float", kind: "call" },
  numeric: { python: "float", kind: "call" },
};

const GENERATED_HEADER = "# Generated from TypeSpec. Do not edit.";

const ACCESS_TYPE = "sandbox.spec.Access";

const LONG_NAMES = "long_names";

const SHORT_NAMES = "short_names";

const OFF_NAMES = "off_names";

const MIN_ITEMS = "min_items";

const UNLESS = "unless";

const PARSE_ARGUMENTS = "parse_arguments";

export async function $onEmit(context: EmitContext): Promise<void> {
  const { program } = context;
  const modules = new Map<string, Module>();
  const moduleAt = (name: string): Module => {
    const module = modules.get(name) ?? { models: [], enumerations: new Set() };
    modules.set(name, module);
    return module;
  };
  const root: Context = { program, imports: new Map(), module: "" };
  moduleAt(root.module);
  for (const [type] of program.stateMap($lib.stateKeys.command)) {
    const model = type as Model;
    moduleAt(moduleOf(program, model)).models.push(model);
    for (const property of allProperties(model)) {
      const element = elementType(property);
      if (
        !isEnumeration(element) ||
        !membersOf(root, element) ||
        (element.kind === "Enum" && getPythonType(program, element) !== undefined)
      ) {
        continue;
      }
      const source = sourceOf(program, element);
      if (!source.external) moduleAt(source.module).enumerations.add(element);
    }
  }
  const files = [...modules].map(([module, { models, enumerations }]) => {
    const ctx: Context = { program, imports: new Map(), module };
    if (module) checkIdentifier(ctx, module, models[0] ?? [...enumerations][0]);
    const blocks = [
      ...(module ? [] : [renderRuntime(ctx)]),
      ...[...enumerations].map((type) => renderEnumeration(ctx, type)),
      ...models.flatMap((model) => renderCommand(ctx, model)),
    ];
    return {
      path: resolvePath(context.emitterOutputDir, "spec", ...(module ? [module] : []), "__init__.py"),
      content: [[GENERATED_HEADER, renderImports(ctx)].filter(Boolean).join("\n\n"), ...blocks].join("\n\n\n") + "\n",
    };
  });
  if (program.hasError()) return;
  for (const file of files) await emitFile(program, file);
}

function moduleOf(program: Program, model: Model): string {
  const path = getSourceLocation(model).file.path;
  return path === entryFile(program) ? "" : moduleName(path);
}

function isEnumeration(type: Type): type is Enumeration {
  return type.kind === "Enum" || (type.kind === "Union" && type.name !== undefined);
}

function membersOf(ctx: Context, type: Enumeration): EnumMemberSpec[] | undefined {
  const members = type.kind === "Enum" ? enumMembers(ctx, type) : unionEnumMembers(ctx, type);
  return members?.length && members.every((member) => typeof member.value === "string") ? members : undefined;
}

function renderEnumeration(ctx: Context, type: Enumeration): string {
  checkIdentifier(ctx, type.name, type);
  return type.kind === "Enum"
    ? renderEnum(ctx, type.name, getDoc(ctx.program, type), enumMembers(ctx, type), enumBases(ctx, type))
    : renderUnion(ctx, type);
}

function renderRuntime(ctx: Context): string {
  addImport(ctx, "dataclasses", "MISSING");
  addImport(ctx, "dataclasses", "Field");
  addImport(ctx, "dataclasses", "fields");
  addImport(ctx, "enum", "StrEnum");
  addImport(ctx, "types", "UnionType");
  addImport(ctx, "typing", "Any");
  addImport(ctx, "typing", "Self");
  addImport(ctx, "typing", "get_args");
  addImport(ctx, "typing", "get_origin");
  addImport(ctx, "typing", "override");
  addImport(ctx, "click");
  addImport(ctx, "click.core", "ParameterSource");
  return [
    "class EnumChoice(click.Choice[Any]):",
    "    @override",
    "    def normalize_choice(self: Self, choice: object, ctx: click.Context | None) -> str:",
    "        return super().normalize_choice(str(choice), ctx)",
    "",
    "",
    "def parameter(source: Field[Any]) -> click.Parameter:",
    "    kind: Any = get_args(source.type)[0] if isinstance(source.type, UnionType) else source.type",
    "    repeated: bool = get_origin(kind) is list",
    "    element: Any = get_args(kind)[0] if repeated else kind",
    "    settings: dict[str, Any] = {",
    '        "type": EnumChoice(element)',
    "        if isinstance(element, type) and issubclass(element, StrEnum)",
    "        else element,",
    '        **({} if source.default is MISSING else {"default": source.default}),',
    "    }",
    "    names: list[str] = [",
    `        *source.metadata.get(${pyPrimitive(SHORT_NAMES)}, []),`,
    `        *source.metadata.get(${pyPrimitive(LONG_NAMES)}, []),`,
    "    ]",
    "    if not names:",
    "        if repeated:",
    "            return click.Argument(",
    "                [source.name],",
    "                nargs=-1,",
    `                required=source.metadata.get(${pyPrimitive(MIN_ITEMS)}, 0) > 0,`,
    "                **settings,",
    "            )",
    `        return click.Argument([source.name], required=${pyPrimitive(UNLESS)} in source.metadata or None, **settings)`,
    "    option: click.Option = click.Option(",
    "        [*names, source.name],",
    '        is_flag=settings["type"] is bool,',
    "        multiple=repeated,",
    "        required=not repeated and source.default is MISSING,",
    "        **settings,",
    "    )",
    `    option.secondary_opts = [*source.metadata.get(${pyPrimitive(OFF_NAMES)}, [])]`,
    "    return option",
    "",
    "",
    `def ${PARSE_ARGUMENTS}(command: type[Any], name: str, arguments: list[str]) -> dict[str, Any]:`,
    "    parameters: dict[str, click.Parameter] = {source.name: parameter(source) for source in fields(command)}",
    "    options: dict[str, click.Parameter] = {",
    "        key: item for key, item in parameters.items() if isinstance(item, click.Option)",
    "    }",
    "    given: click.Context = click.Command(name, add_help_option=False, params=[*options.values()]).make_context(",
    "        name, [*arguments], allow_extra_args=True",
    "    )",
    "    positionals: dict[str, click.Parameter] = {",
    "        source.name: parameters[source.name]",
    "        for source in fields(command)",
    "        if source.name not in options",
    "        and not any(",
    "            given.get_parameter_source(option) is ParameterSource.COMMANDLINE",
    `            for option in source.metadata.get(${pyPrimitive(UNLESS)}, [])`,
    "        )",
    "    }",
    "    values: dict[str, Any] = {",
    "        **given.params,",
    "        **click.Command(name, add_help_option=False, params=[*positionals.values()])",
    '        .make_context(name, ["--", *given.args])',
    "        .params,",
    "    }",
    "    empty: dict[str, list[Any] | None] = {",
    "        source.name: None if source.default is None else [] for source in fields(command)",
    "    }",
    "    return {",
    "        key: [*values[item.name]] or empty[key] if item.multiple or item.nargs == -1 else values[item.name]",
    "        for key, item in {**options, **positionals}.items()",
    "    }",
  ].join("\n");
}

function renderCommand(ctx: Context, model: Model): string[] {
  const { program } = ctx;
  const command = pyPrimitive(getCommand(program, model) ?? model.name);
  checkIdentifier(ctx, model.name, model);
  addImport(ctx, "dataclasses", "dataclass");
  addImport(ctx, "typing", "Self");
  const fields = fieldsOf(ctx, model);
  const effects = fields.flatMap((field) => {
    const effect = getEffect(program, field.property);
    return effect === undefined ? [] : [{ field, effect }];
  });
  const body = [
    ...docLines(getDoc(program, model)),
    ...fields.flatMap((field) => [
      `    ${field.property.name}: ${declared(ctx, field)}`,
      ...docLines(getDoc(program, field.property)),
    ]),
    ...(effects.length ? renderAccess(ctx, model, effects) : []),
    ...renderParse(ctx, command),
  ];
  return [
    ...(effects.length ? [renderFieldEnum(ctx, model, fields)] : []),
    ["@dataclass(kw_only=True)", `class ${model.name}:`, ...body].join("\n"),
  ];
}

function fieldsOf(ctx: Context, model: Model): Field[] {
  return allProperties(model).map((property) => {
    checkIdentifier(ctx, property.name, property);
    const element = elementOf(ctx, property, elementType(property));
    return {
      ...element,
      property,
      option: isOption(ctx.program, property),
      long: getLongNames(ctx.program, property) ?? [],
      short: getShortNames(ctx.program, property) ?? [],
      repeated: isArray(property),
      fallback: fallbackOf(ctx, property, element),
    };
  });
}

function elementOf(ctx: Context, property: ModelProperty, type: Type): Element {
  if (isEnumeration(type)) {
    const members = membersOf(ctx, type);
    if (members) {
      const python = type.kind === "Enum" ? enumName(ctx, type) : named(ctx, type, type.name);
      return { python, kind: "call", members };
    }
  }
  if (type.kind === "Scalar") {
    const python = getPythonType(ctx.program, type);
    if (python !== undefined) return { python: importPython(ctx, python), kind: "call" };
    for (let scalar: Scalar | undefined = type; scalar; scalar = scalar.baseScalar) {
      if (Object.hasOwn(SCALARS, scalar.name)) return SCALARS[scalar.name];
    }
  }
  reportDiagnostic(ctx.program, {
    code: "unsupported-type",
    format: { type: getTypeName(type), name: property.name },
    target: property,
  });
  return { python: "object", kind: "text" };
}

function fallbackOf(ctx: Context, property: ModelProperty, element: Element): string | undefined {
  const value = property.defaultValue;
  if (value === undefined) return property.optional ? "None" : undefined;
  switch (value.valueKind) {
    case "BooleanValue":
      return pyPrimitive(value.value);
    case "StringValue":
      return element.members ? memberOf(element, value.value) : convert(element, pyPrimitive(value.value));
    case "EnumValue":
      return memberOf(element, value.value.value ?? value.value.name);
    case "NumericValue":
      return value.value.toString();
    case "ArrayValue":
      if (value.values.length === 0) return undefined;
      break;
  }
  reportDiagnostic(ctx.program, {
    code: "unsupported-type",
    format: { type: getTypeName(value.type), name: property.name },
    target: property,
  });
  return "None";
}

function memberOf(element: Element, value: string | number): string {
  return `${element.python}.${element.members?.find((member) => member.value === value)?.name}`;
}

function annotation(field: Field): string {
  const type = field.repeated ? `list[${field.python}]` : field.python;
  return field.property.optional && !field.property.defaultValue ? `${type} | None` : type;
}

function declared(ctx: Context, field: Field): string {
  const minimum = field.repeated && !field.option ? (getMinItems(ctx.program, field.property) ?? 0) : 0;
  const unless = getUnless(ctx.program, field.property);
  const off = getSwitch(ctx.program, field.property)?.off ?? [];
  const metadata = [
    ...(field.long.length ? [`${pyPrimitive(LONG_NAMES)}: [${field.long.map(pyPrimitive).join(", ")}]`] : []),
    ...(field.short.length ? [`${pyPrimitive(SHORT_NAMES)}: [${field.short.map(pyPrimitive).join(", ")}]`] : []),
    ...(off.length ? [`${pyPrimitive(OFF_NAMES)}: [${off.map(pyPrimitive).join(", ")}]`] : []),
    ...(minimum > 0 ? [`${pyPrimitive(MIN_ITEMS)}: ${minimum}`] : []),
    ...(unless ? [`${pyPrimitive(UNLESS)}: [${unless.map((option) => pyPrimitive(option.name)).join(", ")}]`] : []),
  ];
  const factory = field.property.defaultValue?.valueKind === "ArrayValue";
  if (!metadata.length && !factory) {
    return field.fallback === undefined ? annotation(field) : `${annotation(field)} = ${field.fallback}`;
  }
  addImport(ctx, "dataclasses", "field");
  const settings = [
    ...(factory ? ["default_factory=list"] : field.fallback === undefined ? [] : [`default=${field.fallback}`]),
    ...(metadata.length ? [`metadata={${metadata.join(", ")}}`] : []),
  ];
  return `${annotation(field)} = field(${settings.join(", ")})`;
}

function convert(element: Element, expression: string): string {
  return element.kind === "text" ? expression : `${element.python}(${expression})`;
}

function renderFieldEnum(ctx: Context, model: Model, fields: Field[]): string {
  addImport(ctx, "enum", "StrEnum");
  return [
    `class ${model.name}Field(StrEnum):`,
    ...fields.flatMap(({ property }) => [
      `    ${constantName(property.name)} = ${pyPrimitive(property.name)}`,
      ...docLines(getDoc(ctx.program, property)),
    ]),
  ].join("\n");
}

function renderAccess(ctx: Context, model: Model, effects: FieldEffect[]): string[] {
  const access = importPython(ctx, ACCESS_TYPE);
  return [
    "",
    "    @staticmethod",
    `    def access() -> dict[${model.name}Field, ${access}]:`,
    "        return {",
    ...effects.map(
      ({ field, effect }) =>
        `            ${model.name}Field.${constantName(field.property.name)}: ${access}.${constantName(effect.name)},`,
    ),
    "        }",
  ];
}

function renderParse(ctx: Context, command: string): string[] {
  if (ctx.module) addImport(ctx, "..", PARSE_ARGUMENTS);
  return [
    "",
    "    @classmethod",
    "    def parse(cls, arguments: list[str]) -> Self:",
    '        """Parse the words of one command line, not including the command name."""',
    `        return cls(**${PARSE_ARGUMENTS}(cls, ${command}, arguments))`,
  ];
}
