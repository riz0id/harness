import {
  type EmitContext,
  type Enum,
  type EnumMember,
  emitFile,
  getDoc,
  getMinItems,
  getTypeName,
  type Model,
  type ModelProperty,
  type Program,
  type Type,
  type Union,
} from "@typespec/compiler";
import {
  addImport,
  allProperties,
  arrayElement,
  type Context,
  checkIdentifier,
  docLines,
  type EnumMemberSpec,
  enumBases,
  enumMembers,
  enumName,
  getEffect,
  getPythonType,
  importPython,
  isArray,
  isFlag,
  named,
  PYTHON_SCALARS,
  pyLiteral,
  pyPrimitive,
  renderAccess,
  renderEnum,
  renderFieldEnum,
  renderModule,
  scalarBase,
  sourceOf,
  specPath,
  unionEnumMembers,
} from "typespec-python";
import {
  getCommand,
  getFixed,
  getFlagShorthands,
  getImplicit,
  getLongNames,
  getShortNames,
  getSwitch,
  getUnless,
  type Implicit,
  isOption,
} from "./decorators.js";
import { $lib, reportDiagnostic } from "./lib.js";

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

const LONG_NAMES = "long_names";

const SHORT_NAMES = "short_names";

const OFF_NAMES = "off_names";

const SHORTHANDS = "shorthands";

const MIN_ITEMS = "min_items";

const UNLESS = "unless";

const PARSE_ARGUMENTS = "parse_arguments";

const FORMAT_ARGUMENTS = "format_arguments";

const SANDBOX_TYPE = "sandbox.Sandbox";

const PATH_TYPE = "pathlib.Path";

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
      const element = arrayElement(property.type);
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
      path: specPath(context.emitterOutputDir, module, "__init__.py"),
      content: renderModule(ctx, blocks),
    };
  });
  if (program.hasError()) return;
  for (const file of files) await emitFile(program, file);
}

function moduleOf(program: Program, model: Model): string {
  return sourceOf(program, model).module;
}

function isEnumeration(type: Type): type is Enumeration {
  return type.kind === "Enum" || (type.kind === "Union" && type.name !== undefined);
}

function membersOf(ctx: Context, type: Enumeration): EnumMemberSpec[] | undefined {
  const members =
    type.kind === "Enum" ? enumMembers(ctx, type) : unionEnumMembers(ctx, type);
  const flag = type.kind === "Enum" && isFlag(ctx.program, type);
  return members?.length &&
    members.every((member) =>
      flag ? Number.isInteger(member.value) : typeof member.value === "string",
    )
    ? members
    : undefined;
}

function renderEnumeration(ctx: Context, type: Enumeration): string {
  checkIdentifier(ctx, type.name, type);
  return type.kind === "Enum"
    ? renderEnum(
        ctx,
        type.name,
        getDoc(ctx.program, type),
        enumMembers(ctx, type),
        enumBases(ctx, type),
      )
    : renderEnum(
        ctx,
        type.name,
        getDoc(ctx.program, type),
        membersOf(ctx, type) ?? [],
        [],
      );
}

function renderRuntime(ctx: Context): string {
  addImport(ctx, "dataclasses", "MISSING");
  addImport(ctx, "dataclasses", "Field");
  addImport(ctx, "dataclasses", "fields");
  addImport(ctx, "enum", "Flag");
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
    "class FlagChoice(click.ParamType[Flag]):",
    '    name: str = "flags"',
    "",
    "    def __init__(self: Self, flag: type[Flag]) -> None:",
    "        self.flag: type[Flag] = flag",
    "",
    "    @override",
    "    def convert(",
    "        self: Self, value: Any, param: click.Parameter | None, ctx: click.Context | None",
    "    ) -> Flag:",
    "        if isinstance(value, self.flag):",
    "            return value",
    '        words: list[str] = str(value).split(",")',
    "        unknown: list[str] = [",
    "            word for word in words if word.upper() not in self.flag.__members__",
    "        ]",
    "        if unknown:",
    '            self.fail(f"{unknown[0]!r} is not a valid attribute", param, ctx)',
    "        combined: Flag = self.flag(0)",
    "        for word in words:",
    "            combined: Flag = combined | self.flag[word.upper()]",
    "        return combined",
    "",
    "",
    "def parameter(source: Field[Any]) -> click.Parameter:",
    "    kind: Any = get_args(source.type)[0] if isinstance(source.type, UnionType) else source.type",
    "    repeated: bool = get_origin(kind) is list",
    "    element: Any = get_args(kind)[0] if repeated else kind",
    "    settings: dict[str, Any] = {",
    '        "type": FlagChoice(element)',
    "        if isinstance(element, type) and issubclass(element, Flag)",
    "        else EnumChoice(element)",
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
    "def shorthands(source: Field[Any]) -> dict[str, click.Option]:",
    "    return {",
    '        f"{source.name}_{index}": click.Option(',
    '            [spelling, f"{source.name}_{index}"], flag_value=value, default=None',
    "        )",
    "        for index, (spelling, value) in enumerate(",
    `            source.metadata.get(${pyPrimitive(SHORTHANDS)}, {}).items()`,
    "        )",
    "    }",
    "",
    "",
    `def ${PARSE_ARGUMENTS}(command: type[Any], name: str, arguments: list[str]) -> dict[str, Any]:`,
    "    parameters: dict[str, click.Parameter] = {source.name: parameter(source) for source in fields(command)}",
    "    options: dict[str, click.Parameter] = {",
    "        key: item for key, item in parameters.items() if isinstance(item, click.Option)",
    "    }",
    "    extras: dict[str, tuple[str, click.Option]] = {",
    "        internal: (source.name, option)",
    "        for source in fields(command)",
    "        for internal, option in shorthands(source).items()",
    "    }",
    "    given: click.Context = click.Command(name, add_help_option=False, params=[*options.values(), *(option for _, option in extras.values())]).make_context(",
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
    "    for internal, (key, _) in extras.items():",
    "        shorthand: Any = given.params[internal]",
    "        if shorthand is not None:",
    "            values[key] = shorthand if values[key] is None else values[key] | shorthand",
    "    empty: dict[str, list[Any] | None] = {",
    "        source.name: None if source.default is None else [] for source in fields(command)",
    "    }",
    "    return {",
    "        key: [*values[item.name]] or empty[key] if item.multiple or item.nargs == -1 else values[item.name]",
    "        for key, item in {**options, **positionals}.items()",
    "    }",
    "",
    "",
    `def ${FORMAT_ARGUMENTS}(command: Any) -> list[str]:`,
    "    options: list[str] = []",
    "    positionals: list[str] = []",
    "    for source in fields(command):",
    "        value: Any = getattr(command, source.name)",
    `        short: list[str] = [*source.metadata.get(${pyPrimitive(SHORT_NAMES)}, [])]`,
    `        long: list[str] = [*source.metadata.get(${pyPrimitive(LONG_NAMES)}, [])]`,
    "        if value is None or ((short or long) and value == source.default):",
    "            continue",
    "        if isinstance(value, bool):",
    `            options.extend([*short, *long][:1] if value else source.metadata.get(${pyPrimitive(OFF_NAMES)}, [])[:1])`,
    "            continue",
    "        for item in value if isinstance(value, list) else [value]:",
    '            text: str = ",".join(str(member.name).lower() for member in item) if isinstance(item, Flag) else str(item)',
    "            if long:",
    '                options.append(f"{long[0]}={text}")',
    "            elif short:",
    "                options.extend([short[0], text])",
    "            else:",
    "                positionals.append(text)",
    '    return [*options, *(["--", *positionals] if positionals else [])]',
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
    return effect === undefined ? [] : [{ property: field.property, effect }];
  });
  const body = [
    ...docLines(getDoc(program, model)),
    ...fields.flatMap((field) => [
      `    ${field.property.name}: ${declared(ctx, field)}`,
      ...docLines(getDoc(program, field.property)),
    ]),
    ...(effects.length ? renderAccess(ctx, `${model.name}Field`, effects) : []),
    ...renderParse(ctx, command),
    ...renderCheck(ctx, effects),
    ...renderStart(ctx, command, getFixed(program, model)),
  ];
  return [
    ...(effects.length
      ? renderFieldEnum(
          ctx,
          `${model.name}Field`,
          fields.map(({ property }) => property),
        )
      : []),
    ["@dataclass(kw_only=True)", `class ${model.name}:`, ...body].join("\n"),
  ];
}

function fieldsOf(ctx: Context, model: Model): Field[] {
  return allProperties(model).map((property) => {
    checkIdentifier(ctx, property.name, property);
    const element = elementOf(ctx, property, arrayElement(property.type));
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
      const python =
        type.kind === "Enum" ? enumName(ctx, type) : named(ctx, type, type.name);
      return { python, kind: "call", members };
    }
  }
  if (type.kind === "Scalar") {
    const python = getPythonType(ctx.program, type);
    if (python !== undefined)
      return { python: importPython(ctx, python), kind: "call" };
    const name = scalarBase(type, Object.keys(PYTHON_SCALARS));
    if (name !== undefined) {
      const python = PYTHON_SCALARS[name];
      return { python, kind: python === "str" ? "text" : "call" };
    }
  }
  reportDiagnostic(ctx.program, {
    code: "unsupported-type",
    format: { type: getTypeName(type), name: property.name },
    target: property,
  });
  return { python: "object", kind: "text" };
}

function fallbackOf(
  ctx: Context,
  property: ModelProperty,
  element: Element,
): string | undefined {
  const value = property.defaultValue;
  if (value === undefined) return property.optional ? "None" : undefined;
  switch (value.valueKind) {
    case "BooleanValue":
      return pyPrimitive(value.value);
    case "StringValue":
      return element.members
        ? memberOf(element, value.value)
        : convert(element, pyPrimitive(value.value));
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
  return field.property.optional && !field.property.defaultValue
    ? `${type} | None`
    : type;
}

function declared(ctx: Context, field: Field): string {
  const minimum =
    field.repeated && !field.option
      ? (getMinItems(ctx.program, field.property) ?? 0)
      : 0;
  const unless = getUnless(ctx.program, field.property);
  const off = getSwitch(ctx.program, field.property)?.off ?? [];
  const shorthands = getFlagShorthands(ctx.program, field.property);
  const metadata = [
    ...(field.long.length
      ? [`${pyPrimitive(LONG_NAMES)}: [${field.long.map(pyPrimitive).join(", ")}]`]
      : []),
    ...(field.short.length
      ? [`${pyPrimitive(SHORT_NAMES)}: [${field.short.map(pyPrimitive).join(", ")}]`]
      : []),
    ...(off.length
      ? [`${pyPrimitive(OFF_NAMES)}: [${off.map(pyPrimitive).join(", ")}]`]
      : []),
    ...(shorthands.length
      ? [
          `${pyPrimitive(SHORTHANDS)}: {${shorthands.flatMap(({ names, value }) => names.map((spelling) => `${pyPrimitive(spelling)}: ${pyLiteral(ctx, value)}`)).join(", ")}}`,
        ]
      : []),
    ...(minimum > 0 ? [`${pyPrimitive(MIN_ITEMS)}: ${minimum}`] : []),
    ...(unless
      ? [
          `${pyPrimitive(UNLESS)}: [${unless.map((option) => pyPrimitive(option.name)).join(", ")}]`,
        ]
      : []),
  ];
  const factory = field.property.defaultValue?.valueKind === "ArrayValue";
  if (!metadata.length && !factory) {
    return field.fallback === undefined
      ? annotation(field)
      : `${annotation(field)} = ${field.fallback}`;
  }
  addImport(ctx, "dataclasses", "field");
  const settings = [
    ...(factory
      ? ["default_factory=list"]
      : field.fallback === undefined
        ? []
        : [`default=${field.fallback}`]),
    ...(metadata.length ? [`metadata={${metadata.join(", ")}}`] : []),
  ];
  return `${annotation(field)} = field(${settings.join(", ")})`;
}

function convert(element: Element, expression: string): string {
  return element.kind === "text" ? expression : `${element.python}(${expression})`;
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

function renderCheck(
  ctx: Context,
  effects: { property: ModelProperty; effect: EnumMember }[],
): string[] {
  const sandbox = importPython(ctx, SANDBOX_TYPE);
  const checks = effects.flatMap(({ property, effect }) =>
    checkStatements(ctx, property, effect),
  );
  return [
    "",
    `    def check(self: Self, sandbox: ${sandbox}) -> None:`,
    '        """Check the paths of this command against the sandbox."""',
    ...(checks.length ? checks.map((line) => `        ${line}`) : ["        pass"]),
  ];
}

function checkStatements(
  ctx: Context,
  property: ModelProperty,
  effect: EnumMember,
): string[] {
  const value = `self.${property.name}`;
  const access = pyLiteral(ctx, effect);
  const absent = property.optional && !property.defaultValue;
  const method = isPathList(ctx.program, property) ? "check_tree" : "check";
  const implicit = getImplicit(ctx.program, property);
  if (!isArray(property)) {
    const line = `sandbox.${method}(${value}, ${access})`;
    return absent ? [`if ${value} is not None:`, `    ${line}`] : [line];
  }
  const iterable =
    implicit === undefined
      ? absent
        ? `${value} or []`
        : value
      : `${value} or ${standIn(implicit)}`;
  return [`for path in ${iterable}:`, `    sandbox.${method}(path, ${access})`];
}

function isPathList(program: Program, property: ModelProperty): boolean {
  const element = arrayElement(property.type);
  return (
    isArray(property) &&
    element.kind === "Scalar" &&
    getPythonType(program, element) === PATH_TYPE
  );
}

function condition(options: ModelProperty[]): string {
  return options.map((option) => `self.${option.name}`).join(" or ");
}

function standIn(implicit: Implicit): string {
  const path = `[Path(${pyPrimitive(implicit.path)})]`;
  return implicit.options.length === 0
    ? path
    : `(${path} if ${condition(implicit.options)} else [])`;
}

function renderStart(ctx: Context, command: string, fixed: string[]): string[] {
  addImport(ctx, "subprocess");
  addImport(ctx, "pathlib", "Path");
  if (ctx.module) addImport(ctx, "..", FORMAT_ARGUMENTS);
  const sandbox = importPython(ctx, SANDBOX_TYPE);
  return [
    "",
    "    def start(",
    "        self: Self,",
    `        sandbox: ${sandbox},`,
    "        executable: Path,",
    "        environment: dict[str, str],",
    "        stdin: int,",
    "        stdout: int,",
    "        stderr: int,",
    "    ) -> subprocess.Popen[bytes]:",
    '        """Start this command in the root of the sandbox, without checking it."""',
    "        return subprocess.Popen(",
    `            [${[command, ...fixed.map(pyPrimitive), `*${FORMAT_ARGUMENTS}(self)`].join(", ")}],`,
    "            executable=executable,",
    "            cwd=sandbox.root,",
    "            env=environment,",
    "            stdin=stdin,",
    "            stdout=stdout,",
    "            stderr=stderr,",
    "        )",
  ];
}
