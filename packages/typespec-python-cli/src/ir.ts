import {
  getBaseFileName,
  getDeprecationDetails,
  getDoc,
  getMaxValue,
  getMinValue,
  getSourceLocation,
  getSummary,
  isArrayModelType,
  isTemplateDeclaration,
  navigateProgram,
  type Enum,
  type EnumValue,
  type Model,
  type ModelProperty,
  type Program,
  type Scalar,
  type Type,
  type Union,
} from "@typespec/compiler";
import { argumentsOf } from "./decorators.js";
import { reportDiagnostic } from "./lib.js";

export type Ty =
  | { kind: "string" }
  | { kind: "integer" }
  | { kind: "boolean" }
  | { kind: "list"; item: Ty }
  | { kind: "declared"; name: string }
  | { kind: "literal"; value: string }
  | { kind: "union"; members: Ty[] };

export interface Field {
  name: string;
  field: string;
  ty: Ty;
  optional: boolean;
  repeat: "*" | "+" | undefined;
  doc: string | undefined;
  minimum: number | undefined;
  maximum: number | undefined;
  access: string | undefined;
}

export interface EnumMemberIR {
  name: string;
  value: string;
  aliases: string[];
}

export interface EnumIR {
  name: string;
  doc: string | undefined;
  members: EnumMemberIR[];
}

export interface VariantIR {
  name: string;
  ty: Ty;
  closers: string[] | undefined;
}

export interface UnionIR {
  name: string;
  doc: string | undefined;
  variants: VariantIR[];
}

export interface ModelIR {
  name: string;
  doc: string | undefined;
  fields: Field[];
  token: string | undefined;
  tuple: boolean;
  form: boolean;
}

export interface OptionIR {
  name: string;
  field: string;
  doc: string | undefined;
  spellings: string[];
  canonical: string;
  negations: string[];
  shape: "flag" | "count" | "single" | "repeat";
  takes: "none" | "required" | "optional" | "adjacent";
  ty: Ty;
  implicit: string | undefined;
  separator: string | undefined;
  optional: boolean;
  maximumCount: number | undefined;
  minimum: number | undefined;
  maximum: number | undefined;
  deprecation: string | undefined;
  conflicts: string[];
  access: string | undefined;
}

export interface FormRef {
  name: string;
  requires: string | undefined;
  expression: string | undefined;
}

export interface CommandIR {
  name: string;
  model: string;
  doc: string | undefined;
  summary: string | undefined;
  options: OptionIR[];
  forms: FormRef[];
  result: string | undefined;
}

export interface OperatorIR {
  className: string;
  words: string[];
  precedence: number;
  implied: boolean;
}

export interface GroupIR {
  className: string;
  name: string;
  open: string[];
  close: string;
}

export interface PrefixIR {
  className: string;
  name: string;
  words: string[];
}

export interface Expansion {
  word: string;
  env: Record<string, string>;
}

export interface LeafIR {
  className: string;
  name: string;
  doc: string | undefined;
  ty: Ty | undefined;
  template: string;
  separator: string | undefined;
  words: Expansion[];
  bindings: Record<string, string[]>;
  minimum: number | undefined;
  maximum: number | undefined;
  conflicts: string[];
  access: string | undefined;
}

export interface ExpressionIR {
  name: string;
  doc: string | undefined;
  operators: OperatorIR[];
  groups: GroupIR[];
  prefixes: PrefixIR[];
  leaves: LeafIR[];
}

export interface ModuleIR {
  name: string;
  enums: EnumIR[];
  unions: UnionIR[];
  models: ModelIR[];
  commands: CommandIR[];
  expression: ExpressionIR | undefined;
}

export type DeclaredKind = "enum" | "union" | "token" | "tuple" | "form" | "model" | "expression";

export interface DeclaredInfo {
  module: string;
  kind: DeclaredKind;
  values: string[];
  fields: Field[];
  variants: VariantIR[];
  checked: boolean;
}

export type DeclaredMap = Map<string, DeclaredInfo>;

export interface BuildResult {
  modules: ModuleIR[];
  declaredIn: DeclaredMap;
}

const PYTHON_KEYWORDS: ReadonlySet<string> = new Set([
  "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del",
  "elif", "else", "except", "finally", "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
  "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
]);

const INTEGER_SCALARS: ReadonlySet<string> = new Set([
  "integer", "int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64", "safeint",
]);

const LIBRARY_NAMESPACES: ReadonlySet<string> = new Set(["Cli", "TypeSpecAccess"]);

export function identifier(name: string): string {
  const snake: string = name.replace(/[^A-Za-z0-9]+/g, "_").toLowerCase();
  return PYTHON_KEYWORDS.has(snake) ? `${snake}_` : snake;
}

export function pascal(name: string): string {
  return name
    .split(/[^A-Za-z0-9]+/)
    .filter((part: string) => part.length > 0)
    .map((part: string) => part[0].toUpperCase() + part.slice(1))
    .join("");
}

export function constant(name: string): string {
  return name.replace(/[^A-Za-z0-9]+/g, "_").toUpperCase();
}

function scalarTy(scalar: Scalar): Ty | undefined {
  let current: Scalar | undefined = scalar;
  while (current !== undefined) {
    if (current.name === "boolean") return { kind: "boolean" };
    if (current.name === "string") return { kind: "string" };
    if (INTEGER_SCALARS.has(current.name)) return { kind: "integer" };
    current = current.baseScalar;
  }
  return undefined;
}

function tyOf(program: Program, type: Type): Ty | undefined {
  switch (type.kind) {
    case "Scalar":
      return scalarTy(type);
    case "String":
      return { kind: "literal", value: type.value };
    case "Enum":
      return { kind: "declared", name: type.name };
    case "Union": {
      if (type.name !== undefined) return { kind: "declared", name: type.name };
      const members: (Ty | undefined)[] = [...type.variants.values()].map((variant) => tyOf(program, variant.type));
      return members.every((member: Ty | undefined): member is Ty => member !== undefined)
        ? { kind: "union", members }
        : undefined;
    }
    case "Model": {
      if (isArrayModelType(program, type)) {
        const item: Ty | undefined = tyOf(program, type.indexer.value);
        return item === undefined ? undefined : { kind: "list", item };
      }
      return type.name === "" ? undefined : { kind: "declared", name: type.name };
    }
    default:
      return undefined;
  }
}

function moduleOf(type: Enum | Union | Model): string | undefined {
  if (LIBRARY_NAMESPACES.has(type.namespace?.name ?? "")) return undefined;
  const location = getSourceLocation(type);
  if (location === undefined) return undefined;
  const path: string = location.file.path;
  if (path.includes("node_modules")) return undefined;
  return getBaseFileName(path).replace(/\.tsp$/, "");
}

function declaredNameOf(program: Program, type: Type): string | undefined {
  const ty: Ty | undefined = tyOf(program, type);
  return ty?.kind === "declared" ? ty.name : undefined;
}

function namesIn(ty: Ty | undefined, into: Set<string>): void {
  if (ty === undefined) return;
  switch (ty.kind) {
    case "declared":
      into.add(ty.name);
      return;
    case "list":
      namesIn(ty.item, into);
      return;
    case "union":
      for (const member of ty.members) namesIn(member, into);
      return;
    default:
      return;
  }
}

function repeatOf(program: Program, property: ModelProperty): "*" | "+" | undefined {
  const count: unknown = argumentsOf(program, property, "count")?.[0];
  return count === "*" || count === "+" ? count : undefined;
}

function accessOf(program: Program, property: ModelProperty): string | undefined {
  const mode: EnumValue | undefined = argumentsOf(program, property, "access")?.[0] as EnumValue | undefined;
  return mode?.value.name;
}

function isPathType(type: Type): boolean {
  return type.kind === "Scalar" && type.name === "path";
}

function accessFor(program: Program, property: ModelProperty): string | undefined {
  const access: string | undefined = accessOf(program, property);
  if (access === undefined && isPathType(property.type)) {
    reportDiagnostic(program, { code: "path-without-access", format: { name: property.name }, target: property });
  }
  return access;
}

function fieldIR(program: Program, property: ModelProperty): Field | undefined {
  const ty: Ty | undefined = tyOf(program, property.type);
  if (ty === undefined) {
    reportDiagnostic(program, { code: "unsupported-type", format: { name: property.name }, target: property });
    return undefined;
  }
  return {
    name: property.name,
    field: identifier(property.name),
    ty,
    optional: property.optional,
    repeat: repeatOf(program, property),
    doc: getDoc(program, property),
    minimum: getMinValue(program, property),
    maximum: getMaxValue(program, property),
    access: accessFor(program, property),
  };
}

function strings(program: Program, target: object, name: string): string[] {
  return (argumentsOf(program, target, name) ?? []).map(String);
}

function enumIR(program: Program, value: Enum): EnumIR {
  const members: EnumMemberIR[] = [...value.members.values()].map((member) => ({
    name: constant(member.name),
    value: String(member.value ?? member.name),
    aliases: strings(program, member, "aliases"),
  }));
  return { name: value.name, doc: getDoc(program, value), members };
}

function unionIR(program: Program, value: Union): UnionIR {
  const variants: VariantIR[] = [];
  for (const variant of value.variants.values()) {
    const ty: Ty | undefined = tyOf(program, variant.type);
    if (ty === undefined) {
      reportDiagnostic(program, { code: "unsupported-type", format: { name: String(variant.name) }, target: variant.type });
      continue;
    }
    const closers: unknown[] | undefined = argumentsOf(program, variant, "listClose");
    variants.push({ name: String(variant.name), ty, closers: closers?.map(String) });
  }
  return { name: value.name ?? "", doc: getDoc(program, value), variants };
}

function modelIR(program: Program, model: Model): ModelIR {
  const fields: Field[] = [];
  for (const property of model.properties.values()) {
    const field: Field | undefined = fieldIR(program, property);
    if (field !== undefined) fields.push(field);
  }
  const token: unknown = argumentsOf(program, model, "token")?.[0];
  if (typeof token === "string") {
    const placeholders: string[] = token.split(/\{([^}]+)\}/).filter((part: string, index: number) => index % 2 === 1 && part.length > 0);
    if (placeholders.some((name: string) => !fields.some((field: Field) => field.name === name))) {
      reportDiagnostic(program, { code: "invalid-template", format: { template: token }, target: model });
    }
  }
  return {
    name: model.name,
    doc: getDoc(program, model),
    fields,
    token: typeof token === "string" ? token : undefined,
    tuple: argumentsOf(program, model, "tuple") !== undefined,
    form: argumentsOf(program, model, "form") !== undefined,
  };
}

function optionIR(program: Program, property: ModelProperty): OptionIR | undefined {
  const shorts: string[] = strings(program, property, "short");
  const longs: string[] = strings(program, property, "long");
  const spellings: string[] = [...shorts, ...longs];
  if (spellings.length === 0) {
    reportDiagnostic(program, { code: "no-spelling", format: { name: property.name }, target: property });
    return undefined;
  }
  if (!property.optional) {
    reportDiagnostic(program, { code: "required-option", format: { name: property.name }, target: property });
  }
  const ty: Ty | undefined = tyOf(program, property.type);
  if (ty === undefined) {
    reportDiagnostic(program, { code: "unsupported-type", format: { name: property.name }, target: property });
    return undefined;
  }
  const count: unknown[] | undefined = argumentsOf(program, property, "count");
  const separator: string | undefined = strings(program, property, "separator")[0];
  const shape: OptionIR["shape"] =
    ty.kind === "boolean"
      ? count === undefined ? "flag" : "count"
      : ty.kind === "list" || count !== undefined || separator !== undefined
        ? "repeat"
        : "single";
  const attach: string | undefined = strings(program, property, "attach")[0];
  const implicit: string | undefined = strings(program, property, "implicit")[0];
  const takes: OptionIR["takes"] =
    shape === "flag" || shape === "count"
      ? "none"
      : attach === "adjacent"
        ? "adjacent"
        : implicit !== undefined
          ? "optional"
          : "required";
  const itemTy: Ty = shape === "repeat" && ty.kind === "list" ? ty.item : ty;
  const conflicts: string[] = (argumentsOf(program, property, "conflicts") ?? []).map(
    (other) => (other as ModelProperty).name,
  );
  const deprecated = getDeprecationDetails(program, property);
  return {
    name: property.name,
    field: identifier(property.name),
    doc: getDoc(program, property),
    spellings,
    canonical: longs[0] ?? shorts[0],
    negations: strings(program, property, "negate"),
    shape,
    takes,
    ty: shape === "count" ? { kind: "integer" } : itemTy,
    implicit,
    separator,
    optional: property.optional,
    maximumCount: shape === "count" ? (count?.[1] as number | undefined) : undefined,
    minimum: getMinValue(program, property),
    maximum: getMaxValue(program, property),
    deprecation: deprecated?.message,
    conflicts,
    access: accessFor(program, property),
  };
}

function expansionsOf(words: string[], bindings: Record<string, string[]>): Expansion[] {
  let expansions: Expansion[] = words.map((word: string) => ({ word, env: {} }));
  for (const [name, values] of Object.entries(bindings)) {
    expansions = expansions.flatMap((entry: Expansion) =>
      values.map((value: string) => ({
        word: entry.word.replace(`{${name}}`, value),
        env: { ...entry.env, [name]: value },
      })),
    );
  }
  return expansions;
}

function expressionIR(program: Program, model: Model, operatorsEnum: Enum): ExpressionIR {
  const members = [...operatorsEnum.members.values()];
  const operators: OperatorIR[] = members.map((member, index: number) => ({
    className: `${model.name}${pascal(member.name)}`,
    words: strings(program, member, "word"),
    precedence: members.length - index,
    implied: argumentsOf(program, member, "implied") !== undefined,
  }));
  const groups: GroupIR[] = [];
  const prefixes: PrefixIR[] = [];
  const leaves: LeafIR[] = [];
  for (const property of model.properties.values()) {
    const className = `${model.name}${pascal(property.name)}`;
    const words: string[] = strings(program, property, "word");
    const close: string | undefined = strings(program, property, "close")[0];
    const ty: Ty | undefined = tyOf(program, property.type);
    if (ty?.kind === "declared" && ty.name === model.name) {
      if (close !== undefined) {
        groups.push({ className, name: property.name, open: words, close });
      } else {
        prefixes.push({ className, name: property.name, words });
      }
      continue;
    }
    const bindings = (argumentsOf(program, property, "vars")?.[0] ?? {}) as Record<string, string[]>;
    leaves.push({
      className,
      name: property.name,
      doc: getDoc(program, property),
      ty,
      template: words[0] ?? "",
      separator: strings(program, property, "separator")[0],
      words: expansionsOf(words, bindings),
      bindings,
      minimum: getMinValue(program, property),
      maximum: getMaxValue(program, property),
      conflicts: ((argumentsOf(program, property, "conflicts") ?? []) as ModelProperty[]).map(
        (other: ModelProperty) => other.name,
      ),
      access: accessFor(program, property),
    });
  }
  return { name: model.name, doc: getDoc(program, model), operators, groups, prefixes, leaves };
}

function commandIR(
  program: Program,
  model: Model,
  name: string,
  expressionName: string | undefined,
): CommandIR {
  const forms: unknown[] = argumentsOf(program, model, "forms") ?? [];
  if (forms.length === 0) {
    reportDiagnostic(program, { code: "no-forms", format: { name }, target: model });
  }
  const formRefs: FormRef[] = forms.flatMap((form: unknown): FormRef[] => {
    const formType = form as Model | Union;
    const members: Model[] =
      formType.kind === "Union" ? [...formType.variants.values()].map((variant) => variant.type as Model) : [formType];
    return members.map((member: Model): FormRef => {
      const requires = argumentsOf(program, member, "requires")?.[0] as ModelProperty | undefined;
      const expression: ModelProperty | undefined = [...member.properties.values()].find(
        (property: ModelProperty) =>
          expressionName !== undefined && declaredNameOf(program, property.type) === expressionName,
      );
      return { name: member.name, requires: requires?.name, expression: expression?.name };
    });
  });
  const options: OptionIR[] = [];
  for (const property of model.properties.values()) {
    const option: OptionIR | undefined = optionIR(program, property);
    if (option !== undefined) options.push(option);
  }
  const seen: Set<string> = new Set<string>();
  for (const spelling of options.flatMap((option: OptionIR) => option.spellings)) {
    if (seen.has(spelling)) {
      reportDiagnostic(program, {
        code: "duplicate-spelling",
        format: { spelling, name },
        target: model,
      });
    }
    seen.add(spelling);
  }
  const summary: string | undefined = getSummary(program, model);
  const returned: Model | undefined = argumentsOf(program, model, "returns")?.[0] as Model | undefined;
  return {
    name,
    model: model.name,
    doc: getDoc(program, model),
    summary,
    options,
    forms: formRefs,
    result: returned?.name,
  };
}

export function buildModules(program: Program): BuildResult {
  const enums = new Map<string, { value: Enum; module: string }>();
  const unions = new Map<string, { value: Union; module: string }>();
  const models = new Map<string, { value: Model; module: string }>();
  navigateProgram(program, {
    enum(value: Enum): void {
      const module: string | undefined = moduleOf(value);
      if (module !== undefined) enums.set(value.name, { value, module });
    },
    union(value: Union): void {
      const module: string | undefined = moduleOf(value);
      if (module !== undefined && value.name !== undefined) unions.set(value.name, { value, module });
    },
    model(value: Model): void {
      const module: string | undefined = moduleOf(value);
      if (module !== undefined && value.name !== "" && !isTemplateDeclaration(value)) {
        models.set(value.name, { value, module });
      }
    },
  });

  const expressionEntry = [...models.values()].find(
    (entry) => argumentsOf(program, entry.value, "operators") !== undefined,
  );
  const expressionName: string | undefined = expressionEntry?.value.name;

  const isCommand = (model: Model): boolean => argumentsOf(program, model, "command") !== undefined;
  const isSpecial = (model: Model): boolean =>
    isCommand(model)
    || argumentsOf(program, model, "operators") !== undefined
    || argumentsOf(program, model, "token") !== undefined
    || argumentsOf(program, model, "tuple") !== undefined
    || argumentsOf(program, model, "form") !== undefined;

  const referenced = new Set<string>();
  const mark = (ty: Ty | undefined): void => {
    const names = new Set<string>();
    namesIn(ty, names);
    for (const name of names) {
      if (referenced.has(name)) continue;
      referenced.add(name);
      const entry = models.get(name);
      if (entry === undefined) continue;
      for (const property of entry.value.properties.values()) mark(tyOf(program, property.type));
    }
  };
  for (const entry of models.values()) {
    if (!isSpecial(entry.value)) continue;
    for (const property of entry.value.properties.values()) mark(tyOf(program, property.type));
  }
  for (const entry of unions.values()) {
    for (const variant of entry.value.variants.values()) mark(tyOf(program, variant.type));
  }
  for (const entry of models.values()) {
    if (!isCommand(entry.value)) continue;
    const returned: Model | undefined = argumentsOf(program, entry.value, "returns")?.[0] as Model | undefined;
    if (returned !== undefined) mark({ kind: "declared", name: returned.name });
  }

  const moduleNames: string[] = [
    ...new Set([...enums.values(), ...unions.values(), ...models.values()].map((entry) => entry.module)),
  ].sort();

  const modules: ModuleIR[] = moduleNames.map((name: string): ModuleIR => {
    const moduleModels: ModelIR[] = [];
    const commands: CommandIR[] = [];
    for (const entry of models.values()) {
      if (entry.module !== name) continue;
      const commandName: unknown = argumentsOf(program, entry.value, "command")?.[0];
      if (typeof commandName === "string") {
        commands.push(commandIR(program, entry.value, commandName, expressionName));
      } else if (argumentsOf(program, entry.value, "operators") === undefined
        && (isSpecial(entry.value) || referenced.has(entry.value.name))) {
        moduleModels.push(modelIR(program, entry.value));
      }
    }
    const expression: ExpressionIR | undefined = [...models.values()]
      .filter((entry) => entry.module === name)
      .map((entry) => {
        const operatorsEnum = argumentsOf(program, entry.value, "operators")?.[0] as Enum | undefined;
        return operatorsEnum === undefined ? undefined : expressionIR(program, entry.value, operatorsEnum);
      })
      .find((result) => result !== undefined);
    return {
      name,
      enums: [...enums.values()].filter((entry) => entry.module === name).map((entry) => enumIR(program, entry.value)),
      unions: [...unions.values()].filter((entry) => entry.module === name).map((entry) => unionIR(program, entry.value)),
      models: moduleModels,
      commands,
      expression,
    };
  });

  const reaching: Set<string> = new Set<string>();
  const reachesTy = (ty: Ty | undefined): boolean => {
    if (ty?.kind === "list") return reachesTy(ty.item);
    return ty?.kind === "declared" && reaching.has(ty.name);
  };
  let grew: boolean = true;
  while (grew) {
    grew = false;
    for (const module of modules) {
      for (const model of module.models) {
        if (reaching.has(model.name)) continue;
        if (model.fields.some((field: Field) => field.access !== undefined || reachesTy(field.ty))) {
          reaching.add(model.name);
          grew = true;
        }
      }
      const expression: ExpressionIR | undefined = module.expression;
      if (
        expression !== undefined
        && !reaching.has(expression.name)
        && expression.leaves.some((leaf: LeafIR) => leaf.access !== undefined || reachesTy(leaf.ty))
      ) {
        reaching.add(expression.name);
        grew = true;
      }
    }
  }

  const declaredIn: DeclaredMap = new Map<string, DeclaredInfo>();
  for (const module of modules) {
    for (const enumIR of module.enums) {
      declaredIn.set(enumIR.name, {
        module: module.name,
        kind: "enum",
        values: enumIR.members.map((member: EnumMemberIR) => member.value),
        fields: [],
        variants: [],
        checked: false,
      });
    }
    for (const unionIR of module.unions) {
      declaredIn.set(unionIR.name, {
        module: module.name,
        kind: "union",
        values: [],
        fields: [],
        variants: unionIR.variants,
        checked: false,
      });
    }
    for (const modelIRValue of module.models) {
      const kind: DeclaredKind = modelIRValue.token !== undefined
        ? "token"
        : modelIRValue.tuple
          ? "tuple"
          : modelIRValue.form
            ? "form"
            : "model";
      declaredIn.set(modelIRValue.name, {
        module: module.name,
        kind,
        values: [],
        fields: modelIRValue.fields,
        variants: [],
        checked: reaching.has(modelIRValue.name),
      });
    }
    if (module.expression !== undefined) {
      declaredIn.set(module.expression.name, {
        module: module.name,
        kind: "expression",
        values: [],
        fields: [],
        variants: [],
        checked: reaching.has(module.expression.name),
      });
    }
  }

  return { modules, declaredIn };
}
