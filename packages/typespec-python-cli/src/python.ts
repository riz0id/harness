import {
  constant,
  identifier,
  pascal,
  type CommandIR,
  type DeclaredMap,
  type EnumIR,
  type ExpressionIR,
  type Field,
  type LeafIR,
  type ModelIR,
  type ModuleIR,
  type OptionIR,
  type Ty,
  type UnionIR,
} from "./ir.js";

interface Context {
  declared: DeclaredMap;
  refs: Set<string>;
}

const HEADER = "# Generated from TypeSpec. Do not edit.";

function json(value: string): string {
  return JSON.stringify(value);
}

function tupleOf(items: string[]): string {
  if (items.length === 0) return "()";
  return `(${items.join(", ")}${items.length === 1 ? "," : ""})`;
}

function bound(value: number | undefined): string {
  return value === undefined ? "None" : String(value);
}

function escapeRegex(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function docLines(doc: string | undefined, indent: string): string[] {
  if (doc === undefined || doc.length === 0) return [];
  let text: string = doc.replaceAll("\\", "\\\\").replaceAll('"""', '\\"\\"\\"');
  if (text.endsWith('"')) text = `${text.slice(0, -1)}\\"`;
  return [`${indent}"""${text.split("\n").join(`\n${indent}`)}"""`];
}

function pyType(ty: Ty, context: Context): string {
  switch (ty.kind) {
    case "string":
      return "str";
    case "integer":
      return "int";
    case "boolean":
      return "bool";
    case "list":
      return `list[${pyType(ty.item, context)}]`;
    case "declared":
      context.refs.add(ty.name);
      return ty.name;
    case "literal":
      return `Literal[${json(ty.value)}]`;
    case "union":
      return ty.members.map((member: Ty) => pyType(member, context)).join(" | ");
  }
}

function convertText(
  ty: Ty,
  text: string,
  name: string,
  minimum: number | undefined,
  maximum: number | undefined,
  context: Context,
): string {
  switch (ty.kind) {
    case "integer":
      return `cli.integer(${text}, ${bound(minimum)}, ${bound(maximum)}, ${json(name)})`;
    case "declared":
      context.refs.add(ty.name);
      return `${ty.name}.from_text(${text})`;
    case "union": {
      const literals: string[] = ty.members
        .filter((member: Ty) => member.kind === "literal")
        .map((member: Ty) => json((member as { value: string }).value));
      const declared: Ty | undefined = ty.members.find((member: Ty) => member.kind === "declared");
      if (declared === undefined) return text;
      context.refs.add((declared as { name: string }).name);
      return `(${text} if ${text} in ${tupleOf(literals)} else ${(declared as { name: string }).name}.from_text(${text}))`;
    }
    default:
      return text;
  }
}

function textOf(ty: Ty, expression: string, context: Context): string {
  switch (ty.kind) {
    case "integer":
    case "boolean":
      return `str(${expression})`;
    case "declared": {
      context.refs.add(ty.name);
      const kind: string | undefined = context.declared.get(ty.name)?.kind;
      if (kind === "enum") return `${expression}.value`;
      if (kind === "token") return `${expression}.to_text()`;
      return `str(${expression})`;
    }
    case "union": {
      const declared: Ty | undefined = ty.members.find((member: Ty) => member.kind === "declared");
      if (declared === undefined) return expression;
      return `(${expression} if isinstance(${expression}, str) else ${textOf(declared, expression, context)})`;
    }
    default:
      return expression;
  }
}

function fieldLines(field: Field, context: Context, indent: string): string[] {
  const base: string = pyType(field.ty, context);
  let line: string;
  if (field.repeat !== undefined) {
    line = `${field.field}: list[${base}] = field(default_factory=list)`;
  } else if (field.ty.kind === "list") {
    line = `${field.field}: ${base} = field(default_factory=list)`;
  } else if (field.optional) {
    line = `${field.field}: ${base} | None = None`;
  } else {
    line = `${field.field}: ${base}`;
  }
  return [`${indent}${line}`, ...docLines(field.doc, indent)];
}

function classBlock(name: string, fields: string[], doc: string | undefined): string {
  const lines: string[] = ["@dataclass(kw_only=True)", `class ${name}:`, ...docLines(doc, "    ")];
  lines.push(...fields.map((line: string) => `    ${line}`));
  if (fields.length === 0 && doc === undefined) lines.push("    pass");
  return lines.join("\n");
}

function enumBlock(value: EnumIR): string {
  const lines: string[] = [`class ${value.name}(StrEnum):`, ...docLines(value.doc, "    ")];
  for (const member of value.members) {
    lines.push(`    ${member.name} = ${json(member.value)}`);
  }
  lines.push("");
  lines.push("    @classmethod");
  lines.push("    def from_text(cls: type[Self], text: str) -> Self:");
  lines.push("        match text:");
  for (const member of value.members) {
    const patterns: string = [member.value, ...member.aliases].map(json).join(" | ");
    lines.push(`            case ${patterns}:`);
    lines.push(`                return cls.${member.name}`);
  }
  lines.push("            case _:");
  lines.push(`                raise cli.UsageError(f"invalid ${value.name}: {text}")`);
  return lines.join("\n");
}

function unionBlock(value: UnionIR, context: Context): string {
  if (!value.variants.some((variant) => variant.closers !== undefined)) {
    const members: string[] = value.variants.map((variant) => pyType(variant.ty, context));
    return `${value.name} = ${members.join(" | ")}`;
  }
  const blocks: string[] = [];
  const names: string[] = [];
  for (const variant of value.variants) {
    const name: string = `${value.name}${pascal(variant.name)}`;
    const fields: string[] = [`args: ${pyType(variant.ty, context)}`];
    blocks.push(classBlock(name, fields, undefined));
    names.push(name);
  }
  blocks.push(`${value.name} = ${names.join(" | ")}`);
  return blocks.join("\n\n\n");
}

function alternation(values: string[]): string {
  const ordered: string[] = [...values].sort((left, right) => right.length - left.length);
  return `(?:${ordered.map(escapeRegex).join("|")})`;
}

function fieldPattern(ty: Ty, last: boolean, context: Context): string {
  const rest: string = last ? ".+" : ".+?";
  switch (ty.kind) {
    case "integer":
      return "[0-9]+";
    case "literal":
      return escapeRegex(ty.value);
    case "declared": {
      const info = context.declared.get(ty.name);
      return info?.kind === "enum" ? alternation(info.values) : rest;
    }
    case "union":
      return `(?:${ty.members.map((member: Ty) => fieldPattern(member, last, context)).join("|")})`;
    default:
      return rest;
  }
}

function tokenPattern(model: ModelIR, template: string, context: Context): string {
  const parts: string[] = template.split(/\{([^}]+)\}/);
  return parts
    .map((part: string, index: number): string => {
      if (index % 2 === 0) return escapeRegex(part);
      const field: Field | undefined = model.fields.find((candidate: Field) => candidate.name === part);
      if (field === undefined) return "";
      const last: boolean = parts
        .slice(index + 1)
        .every((piece: string, offset: number) => offset % 2 === 0 && piece === "");
      return `(?P<${field.field}>${fieldPattern(field.ty, last, context)})${field.optional ? "?" : ""}`;
    })
    .join("");
}

function fromTextOf(field: Field, text: string, context: Context): string {
  const converted: string = convertText(field.ty, text, field.name, field.minimum, field.maximum, context);
  return field.optional ? `None if ${text} is None else ${converted}` : converted;
}

function tokenMethods(model: ModelIR, template: string, context: Context): string[] {
  const pieces: string[] = [];
  for (const [index, part] of template.split(/\{([^}]+)\}/).entries()) {
    if (index % 2 === 0) {
      if (part.length > 0) pieces.push(json(part));
      continue;
    }
    const field: Field | undefined = model.fields.find((candidate: Field) => candidate.name === part);
    if (field === undefined) continue;
    const access: string = `self.${field.field}`;
    const text: string = textOf(field.ty, access, context);
    pieces.push(field.optional ? `"" if ${access} is None else ${text}` : text);
  }
  const args: string[] = model.fields.map(
    (field: Field) => `${field.field}=${fromTextOf(field, `found.group(${json(field.field)})`, context)}`,
  );
  const lines: string[] = [
    "    @classmethod",
    "    def from_text(cls: type[Self], text: str) -> Self:",
    `        found: re.Match[str] | None = re.fullmatch(${json(tokenPattern(model, template, context))}, text)`,
    "        if found is None:",
    `            raise cli.UsageError(f"invalid ${model.name}: {text}")`,
    "        return cls(",
    ...args.map((argument: string) => `            ${argument},`),
    "        )",
    "",
    "    def to_text(self: Self) -> str:",
    '        return "".join(',
    "            [",
    ...pieces.map((piece: string) => `                ${piece},`),
    "            ]",
    "        )",
  ];
  return lines;
}

function modelBlock(model: ModelIR, context: Context): string {
  const lines: string[] = ["@dataclass(kw_only=True)", `class ${model.name}:`, ...docLines(model.doc, "    ")];
  for (const field of model.fields) lines.push(...fieldLines(field, context, "    "));
  if (model.fields.length === 0 && model.doc === undefined && model.token === undefined) lines.push("    pass");
  if (model.token !== undefined) {
    lines.push("");
    lines.push(...tokenMethods(model, model.token, context));
  }
  return lines.join("\n");
}

function leafFields(leaf: LeafIR, context: Context): string[] {
  const fields: string[] = [];
  for (const [name, values] of Object.entries(leaf.bindings)) {
    fields.push(`${identifier(name)}: Literal[${values.map(json).join(", ")}]`);
  }
  if (leaf.ty !== undefined && leaf.ty.kind !== "boolean") {
    fields.push(`value: ${pyType(leaf.ty, context)}`);
  }
  return fields;
}

function expressionBlock(expression: ExpressionIR, context: Context): string {
  const blocks: string[] = [];
  const names: string[] = [];
  for (const group of expression.groups) {
    blocks.push(classBlock(group.className, [`expr: ${expression.name}`], undefined));
    names.push(group.className);
  }
  for (const prefix of expression.prefixes) {
    blocks.push(classBlock(prefix.className, [`expr: ${expression.name}`], undefined));
    names.push(prefix.className);
  }
  for (const leaf of expression.leaves) {
    blocks.push(classBlock(leaf.className, leafFields(leaf, context), leaf.doc));
    names.push(leaf.className);
  }
  for (const operator of expression.operators) {
    const fields: string[] = [`left: ${expression.name}`, `right: ${expression.name}`];
    if (operator.implied) fields.push("explicit: bool");
    blocks.push(classBlock(operator.className, fields, undefined));
    names.push(operator.className);
  }
  blocks.push(`${expression.name} = ${names.join(" | ")}`);
  return blocks.join("\n\n\n");
}

function closerWords(leaf: LeafIR, context: Context): string[][] | undefined {
  const declared: string | undefined = leaf.ty?.kind === "declared" ? leaf.ty.name : undefined;
  const info = declared === undefined ? undefined : context.declared.get(declared);
  if (info === undefined || !info.variants.some((variant) => variant.closers !== undefined)) return undefined;
  return info.variants.map((variant) => variant.closers ?? []);
}

function arityOf(leaf: LeafIR, context: Context): number {
  if (leaf.ty === undefined || leaf.ty.kind === "boolean") return 0;
  if (leaf.ty.kind !== "declared") return 1;
  const info = context.declared.get(leaf.ty.name);
  if (info?.kind === "tuple") return info.fields.length;
  if (info?.kind === "union") return 0;
  return 1;
}

function valueOf(leaf: LeafIR, context: Context): string | undefined {
  const ty: Ty | undefined = leaf.ty;
  if (ty === undefined || ty.kind === "boolean") return undefined;
  if (ty.kind === "list") {
    return `[${convertText(ty.item, "item", leaf.name, leaf.minimum, leaf.maximum, context)} for item in values[0].split(${json(leaf.separator ?? ",")})]`;
  }
  if (ty.kind === "declared") {
    const info = context.declared.get(ty.name);
    if (info?.kind === "tuple") {
      const parts: string[] = info.fields.map(
        (field: Field, index: number) =>
          `${field.field}=${convertText(field.ty, `values[${index}]`, field.name, field.minimum, field.maximum, context)}`,
      );
      context.refs.add(ty.name);
      return `${ty.name}(${parts.join(", ")})`;
    }
    if (info?.kind === "union" && info.variants.some((variant) => variant.closers !== undefined)) {
      const choices: string[] = info.variants.map((variant) => `${ty.name}${pascal(variant.name)}(args=values)`);
      const last: string = choices[choices.length - 1];
      const conditional: string = choices
        .slice(0, -1)
        .map((choice: string, index: number) => `${choice} if variant == ${index} else `)
        .join("");
      return `(${conditional}${last})`;
    }
  }
  return convertText(ty, "values[0]", leaf.name, leaf.minimum, leaf.maximum, context);
}

function grammarBlock(expression: ExpressionIR, context: Context): string {
  const atoms: string[] = [];
  for (const leaf of expression.leaves) {
    const closers: string[][] | undefined = closerWords(leaf, context);
    const closersText: string =
      closers === undefined
        ? ""
        : `, closers=${tupleOf(closers.map((words: string[]) => tupleOf(words.map(json))))}`;
    for (const expansion of leaf.words) {
      const args: string[] = Object.keys(leaf.bindings).map(
        (name: string) => `${identifier(name)}=${json(expansion.env[name] ?? "")}`,
      );
      const value: string | undefined = valueOf(leaf, context);
      if (value !== undefined) args.push(`value=${value}`);
      atoms.push(
        `        cli.Atom(words=${tupleOf([json(expansion.word)])}, arity=${arityOf(leaf, context)}${closersText}, build=lambda values, variant: ${leaf.className}(${args.join(", ")})),`,
      );
    }
  }
  const operators: string[] = expression.operators.map(
    (operator) =>
      `        cli.Operator(words=${tupleOf(operator.words.map(json))}, precedence=${operator.precedence}, implied=${operator.implied ? "True" : "False"}, build=lambda left, right, explicit: ${operator.className}(left=left, right=right${operator.implied ? ", explicit=explicit" : ""})),`,
  );
  const prefixes: string[] = expression.prefixes.map(
    (prefix) => `        cli.Prefix(words=${tupleOf(prefix.words.map(json))}, build=lambda expr: ${prefix.className}(expr=expr)),`,
  );
  const group = expression.groups[0];
  const lines: string[] = [`EXPRESSION: cli.Grammar[${expression.name}] = cli.Grammar(`, "    atoms=("];
  lines.push(...atoms, "    ),", "    operators=(", ...operators, "    ),", "    prefixes=(", ...prefixes, "    ),");
  if (group === undefined) {
    lines.push('    group_open="",', '    group_close="",', "    group=lambda expr: expr,");
  } else {
    lines.push(
      `    group_open=${json(group.open[0] ?? "")},`,
      `    group_close=${json(group.close)},`,
      `    group=lambda expr: ${group.className}(expr=expr),`,
    );
  }
  lines.push(")");
  context.refs.add(expression.name);
  return lines.join("\n");
}

function leafWord(leaf: LeafIR): string {
  if (Object.keys(leaf.bindings).length === 0) return json(leaf.template);
  const text: string = leaf.template.replace(/\{([^}]+)\}/g, (match: string, name: string) => `{${identifier(name)}}`);
  return `f${json(text)}`;
}

function renderExpressionBlock(expression: ExpressionIR, context: Context): string {
  const cases: string[] = [];
  const add = (pattern: string, result: string): void => {
    cases.push(`        case ${pattern}:`);
    cases.push(`            return ${result}`);
  };
  for (const group of expression.groups) {
    add(`${group.className}(expr=inner)`, `[${json(group.open[0] ?? "")}, *render_expression(inner), ${json(group.close)}]`);
  }
  for (const prefix of expression.prefixes) {
    add(`${prefix.className}(expr=inner)`, `[${json(prefix.words[0] ?? "")}, *render_expression(inner)]`);
  }
  for (const operator of expression.operators) {
    const word: string = json(operator.words[0] ?? "");
    if (operator.implied) {
      add(
        `${operator.className}(left=left, right=right, explicit=explicit)`,
        `[*render_expression(left), *([${word}] if explicit else []), *render_expression(right)]`,
      );
    } else {
      add(`${operator.className}(left=left, right=right)`, `[*render_expression(left), ${word}, *render_expression(right)]`);
    }
  }
  for (const leaf of expression.leaves) {
    const declared: string | undefined = leaf.ty?.kind === "declared" ? leaf.ty.name : undefined;
    const info = declared === undefined ? undefined : context.declared.get(declared);
    if (declared !== undefined && info?.kind === "union" && info.variants.some((variant) => variant.closers !== undefined)) {
      for (const variant of info.variants) {
        const closer: string[] = (variant.closers ?? []).map(json);
        add(
          `${leaf.className}(value=${declared}${pascal(variant.name)}(args=args))`,
          `[${json(leaf.template)}, *args, ${closer.join(", ")}]`,
        );
      }
      continue;
    }
    const patterns: string[] = Object.keys(leaf.bindings).map((name: string) => `${identifier(name)}=${identifier(name)}`);
    const results: string[] = [leafWord(leaf)];
    if (leaf.ty !== undefined && leaf.ty.kind !== "boolean") {
      patterns.push("value=value");
      const tuple = declared === undefined ? undefined : context.declared.get(declared);
      if (tuple?.kind === "tuple") {
        results.push(...tuple.fields.map((field: Field) => textOf(field.ty, `value.${field.field}`, context)));
      } else if (leaf.ty.kind === "list") {
        results.push(`${json(leaf.separator ?? ",")}.join(${textOf(leaf.ty.item, "item", context)} for item in value)`);
      } else {
        results.push(textOf(leaf.ty, "value", context));
      }
    }
    add(`${leaf.className}(${patterns.join(", ")})`, `[${results.join(", ")}]`);
  }
  return [
    `def render_expression(node: ${expression.name}) -> list[str]:`,
    "    match node:",
    ...cases,
  ].join("\n");
}

function presenceOf(option: OptionIR, owner: string): string {
  const access: string = `${owner}.${option.field}`;
  if (option.shape === "count") return `${access} > 0`;
  if (option.shape === "repeat") return `bool(${access})`;
  return `${access} is not None`;
}

function fieldPresence(field: Field, owner: string): string {
  const access: string = `${owner}.${field.field}`;
  return field.repeat !== undefined ? `bool(${access})` : `${access} is not None`;
}

function optionDeclaration(option: OptionIR, context: Context): string[] {
  let line: string;
  if (option.shape === "flag") {
    line = `${option.field}: bool | None = None`;
  } else if (option.shape === "count") {
    line = `${option.field}: int = 0`;
  } else if (option.shape === "repeat") {
    line = `${option.field}: list[${pyType(option.ty, context)}] = field(default_factory=list)`;
  } else {
    line = `${option.field}: ${pyType(option.ty, context)} | None = None`;
  }
  return [`    ${line}`, ...docLines(option.doc, "    ")];
}

function typeExpression(option: OptionIR, context: Context): string {
  if (option.shape === "repeat" && option.separator !== undefined) {
    const item: string = convertText(option.ty, "item", option.name, option.minimum, option.maximum, context);
    return `lambda text: [${item} for item in text.split(${json(option.separator)})]`;
  }
  const value: string = convertText(option.ty, "text", option.name, option.minimum, option.maximum, context);
  return `lambda text: ${value}`;
}

function addArgumentLines(option: OptionIR, context: Context): string[] {
  const spellings: string = option.spellings.map(json).join(", ");
  const dest: string = `dest=${json(option.field)}`;
  if (option.shape === "flag") {
    const primary: string =
      option.deprecation === undefined
        ? `    parser.add_argument(${spellings}, ${dest}, action="store_const", const=True, default=None)`
        : `    parser.add_argument(${spellings}, ${dest}, action=cli.Deprecated, message=${json(option.deprecation)})`;
    const negated: string[] = option.negations.map(
      (negation: string) =>
        `    parser.add_argument(${json(negation)}, ${dest}, action="store_const", const=False, default=None)`,
    );
    return [primary, ...negated];
  }
  if (option.shape === "count") {
    return [`    parser.add_argument(${spellings}, ${dest}, action="count", default=None)`];
  }
  const parts: string[] = [spellings, dest];
  if (option.shape === "repeat") {
    parts.push(option.separator === undefined ? 'action="append"' : 'action="extend"');
  }
  if (option.takes === "optional") {
    parts.push('nargs="?"', `const=(${typeExpression(option, context)})(${json(option.implicit ?? "")})`);
  }
  parts.push(`type=${typeExpression(option, context)}`, "default=None");
  return [`    parser.add_argument(${parts.join(", ")})`];
}

function optionArgument(option: OptionIR): string {
  const access: string = `namespace.${option.field}`;
  if (option.shape === "count") return `${option.field}=${access} or 0`;
  if (option.shape === "repeat") return `${option.field}=${access} or []`;
  return `${option.field}=${access}`;
}

function renderOption(option: OptionIR, context: Context): string[] {
  const canonical: string = json(option.canonical);
  const access: string = `options.${option.field}`;
  if (option.shape === "flag") {
    if (option.negations.length > 0) {
      return [
        `    if ${access} is not None:`,
        `        argv.append(${canonical} if ${access} else ${json(option.negations[0])})`,
      ];
    }
    return [`    if ${access}:`, `        argv.append(${canonical})`];
  }
  if (option.shape === "count") {
    return [`    argv.extend([${canonical}] * ${access})`];
  }
  if (option.shape === "single") {
    return [
      `    if ${access} is not None:`,
      `        argv.append(cli.attached(${canonical}, ${textOf(option.ty, access, context)}))`,
    ];
  }
  if (option.separator !== undefined) {
    return [
      `    if ${access}:`,
      `        argv.append(cli.attached(${canonical}, ${json(option.separator)}.join(${textOf(option.ty, "item", context)} for item in ${access})))`,
    ];
  }
  return [
    `    for item in ${access}:`,
    `        argv.append(cli.attached(${canonical}, ${textOf(option.ty, "item", context)}))`,
  ];
}

function renderFormFields(form: { name: string; expression: string | undefined }, owner: string, context: Context, indent: string): string[] {
  const fields: Field[] = context.declared.get(form.name)?.fields ?? [];
  const lines: string[] = [];
  for (const field of fields) {
    const access: string = `${owner}.${field.field}`;
    if (field.name === form.expression) {
      lines.push(`${indent}if ${access} is not None:`);
      lines.push(`${indent}    argv.extend(render_expression(${access}))`);
    } else if (field.repeat !== undefined) {
      lines.push(`${indent}argv.extend(${access})`);
    } else {
      lines.push(`${indent}argv.append(${textOf(field.ty, access, context)})`);
    }
  }
  return lines;
}

function commandBlock(command: CommandIR, expression: ExpressionIR | undefined, context: Context): string {
  const name: string = command.model;
  const prefix: string = constant(command.name);
  const expressionForm = command.forms.find((form) => form.expression !== undefined);
  const formType: string = command.forms.length === 0 ? "None" : command.forms.map((form) => form.name).join(" | ");
  for (const form of command.forms) context.refs.add(form.name);

  const blocks: string[] = [];

  const flags: string[] = command.options.map(
    (option: OptionIR) =>
      `    cli.Flag(spellings=${tupleOf(option.spellings.map(json))}, takes=${json(option.takes)}, implicit=${option.implicit === undefined ? "None" : json(option.implicit)}),`,
  );
  blocks.push([`${prefix}_FLAGS: tuple[cli.Flag, ...] = (`, ...flags, ")"].join("\n"));

  if (expressionForm === undefined && command.forms.length > 0) {
    const entries: string[] = command.forms.map((form) => {
      const fields: Field[] = context.declared.get(form.name)?.fields ?? [];
      const slots: string[] = fields.map((field: Field) => {
        if (field.repeat === "*") return "cli.Slot(minimum=0, maximum=None)";
        if (field.repeat === "+") return "cli.Slot(minimum=1, maximum=None)";
        return "cli.Slot(minimum=1, maximum=1)";
      });
      const values: string[] = fields.map((field: Field, index: number) =>
        `${field.field}=${field.repeat !== undefined ? `slots[${index}]` : `slots[${index}][0]`}`,
      );
      const requires: string = form.requires === undefined
        ? "None"
        : (() => {
            const option = command.options.find((candidate: OptionIR) => candidate.name === form.requires);
            return `lambda options: ${option === undefined ? "False" : presenceOf(option, "options")}`;
          })();
      return `    cli.Form(name=${json(form.name)}, slots=${tupleOf(slots)}, build=lambda slots: ${form.name}(${values.join(", ")}), requires=${requires}),`;
    });
    blocks.push([`${prefix}_FORMS: tuple[cli.Form[${formType}], ...] = (`, ...entries, ")"].join("\n"));
  }

  const optionFields: string[] = command.options.flatMap((option: OptionIR) => optionDeclaration(option, context));
  blocks.push(
    [
      "@dataclass(kw_only=True)",
      `class ${name}Options:`,
      ...(optionFields.length === 0 ? ["    pass"] : optionFields),
    ].join("\n"),
  );

  blocks.push(
    [
      "@dataclass(kw_only=True)",
      `class ${name}Invocation:`,
      `    options: ${name}Options`,
      `    form: ${formType}`,
      "    notes: list[str] = field(default_factory=list)",
    ].join("\n"),
  );

  const positional: string =
    expressionForm === undefined
      ? "operands"
      : (context.declared
          .get(expressionForm.name)
          ?.fields.find((field: Field) => field.name !== expressionForm.expression)?.field ?? "starting_point");
  const parse: string[] = [
    `def build_${command.name}_parser() -> cli.Parser:`,
    `    parser: cli.Parser = cli.Parser(prog=${json(command.name)})`,
    ...command.options.flatMap((option: OptionIR) => addArgumentLines(option, context)),
    `    parser.add_argument(${json(positional)}, nargs="*")`,
    "    return parser",
    "",
    "",
    `def parse_${command.name}(argv: Sequence[str]) -> ${name}Invocation:`,
  ];
  if (expressionForm === undefined) {
    parse.push(
      `    namespace: argparse.Namespace = build_${command.name}_parser().parse_intermixed_args(cli.normalize(argv, ${prefix}_FLAGS))`,
    );
  } else {
    parse.push(`    head: tuple[list[str], list[str]] = cli.split_head(argv, ${prefix}_FLAGS)`);
    parse.push(
      `    namespace: argparse.Namespace = build_${command.name}_parser().parse_args(cli.normalize(head[0], ${prefix}_FLAGS))`,
    );
  }
  parse.push(`    options: ${name}Options = ${name}Options(`);
  for (const option of command.options) parse.push(`        ${optionArgument(option)},`);
  parse.push("    )");
  for (const option of command.options) {
    if (option.shape === "count" && option.maximumCount !== undefined) {
      parse.push(`    if options.${option.field} > ${option.maximumCount}:`);
      parse.push(`        raise cli.UsageError(${json(`${option.name} is repeated more than ${option.maximumCount} times`)})`);
    }
  }

  if (expressionForm !== undefined && expression !== undefined) {
    const fields: Field[] = context.declared.get(expressionForm.name)?.fields ?? [];
    parse.push(
      `    expression: ${expression.name} | None = None if len(head[1]) == 0 else cli.parse_expression(head[1], 0, EXPRESSION)`,
    );
    const values: string[] = fields.map((field: Field) =>
      field.name === expressionForm.expression ? "expression" : `namespace.${field.field}`,
    );
    parse.push(`    form: ${expressionForm.name} = ${expressionForm.name}(${fields.map((field: Field, index: number) => `${field.field}=${values[index]}`).join(", ")})`);
  } else {
    parse.push(`    form: ${formType} = cli.select_form(${prefix}_FORMS, namespace.operands, options)`);
  }

  for (const option of command.options) {
    for (const target of option.conflicts) {
      const other: OptionIR | undefined = command.options.find((candidate: OptionIR) => candidate.name === target);
      const formField: Field | undefined = (expressionForm === undefined
        ? undefined
        : context.declared.get(expressionForm.name)?.fields.find((field: Field) => field.name === target));
      const presence: string | undefined = other !== undefined
        ? presenceOf(other, "options")
        : formField !== undefined
          ? fieldPresence(formField, "form")
          : undefined;
      if (presence === undefined) continue;
      parse.push(`    if ${presenceOf(option, "options")} and ${presence}:`);
      parse.push(`        raise cli.UsageError(${json(`${option.name} conflicts with ${target}`)})`);
    }
  }
  if (expression !== undefined && expressionForm !== undefined) {
    for (const leaf of expression.leaves) {
      for (const target of leaf.conflicts) {
        const formField: Field | undefined = context.declared.get(expressionForm.name)?.fields.find((field: Field) => field.name === target);
        if (formField === undefined) continue;
        parse.push(`    if form.${expressionForm.expression ?? ""} is not None and cli.has_node(form.${expressionForm.expression ?? ""}, ${leaf.className}) and ${fieldPresence(formField, "form")}:`);
        parse.push(`        raise cli.UsageError(${json(`${leaf.name} conflicts with ${target}`)})`);
      }
    }
  }
  parse.push(`    return ${name}Invocation(options=options, form=form, notes=namespace.notes)`);
  blocks.push(parse.join("\n"));

  const render: string[] = [];
  render.push(`def render_${command.name}(invocation: ${name}Invocation) -> list[str]:`);
  render.push("    argv: list[str] = []");
  render.push(`    options: ${name}Options = invocation.options`);
  for (const option of command.options) render.push(...renderOption(option, context));
  render.push(`    form: ${formType} = invocation.form`);
  if (command.forms.length === 1) {
    render.push(...renderFormFields(command.forms[0], "form", context, "    "));
  } else {
    command.forms.forEach((form, index: number) => {
      render.push(`    ${index === 0 ? "if" : "elif"} isinstance(form, ${form.name}):`);
      render.push(...renderFormFields(form, "form", context, "        "));
    });
  }
  render.push("    return argv");
  blocks.push(render.join("\n"));

  return blocks.join("\n\n\n");
}

function importLines(body: string, module: ModuleIR, context: Context): string[] {
  const standard: string[] = [];
  if (body.includes("argparse.")) standard.push("import argparse");
  if (/\bre\./.test(body)) standard.push("import re");
  if (body.includes("Sequence[")) standard.push("from collections.abc import Sequence");
  const dataclassNames: string[] = [];
  if (body.includes("@dataclass")) dataclassNames.push("dataclass");
  if (body.includes("field(default_factory")) dataclassNames.push("field");
  if (dataclassNames.length > 0) standard.push(`from dataclasses import ${dataclassNames.join(", ")}`);
  if (body.includes("(StrEnum)")) standard.push("from enum import StrEnum");
  const typingNames: string[] = [];
  if (/\bLiteral\[/.test(body)) typingNames.push("Literal");
  if (/\bSelf\b/.test(body)) typingNames.push("Self");
  if (typingNames.length > 0) standard.push(`from typing import ${typingNames.join(", ")}`);

  const local: string[] = [];
  if (body.includes("cli.")) local.push("from .. import cli");
  const foreign: Map<string, string[]> = new Map<string, string[]>();
  for (const name of context.refs) {
    const info = context.declared.get(name);
    if (info === undefined || info.module === module.name) continue;
    foreign.set(info.module, [...(foreign.get(info.module) ?? []), name]);
  }
  for (const moduleName of [...foreign.keys()].sort()) {
    const names: string[] = [...(foreign.get(moduleName) ?? [])].sort();
    local.push(`from .${moduleName} import ${names.join(", ")}`);
  }

  const lines: string[] = [...standard];
  if (standard.length > 0 && local.length > 0) lines.push("");
  lines.push(...local);
  return lines;
}

export function renderModule(module: ModuleIR, declared: DeclaredMap): string {
  const context: Context = { declared, refs: new Set<string>() };
  const blocks: string[] = [];
  for (const enumIR of module.enums) blocks.push(enumBlock(enumIR));
  for (const model of module.models) blocks.push(modelBlock(model, context));
  for (const union of module.unions) blocks.push(unionBlock(union, context));
  if (module.expression !== undefined) {
    blocks.push(expressionBlock(module.expression, context));
    blocks.push(grammarBlock(module.expression, context));
    blocks.push(renderExpressionBlock(module.expression, context));
  }
  for (const command of module.commands) blocks.push(commandBlock(command, module.expression, context));
  const body: string = `${blocks.join("\n\n\n")}\n`;
  const imports: string[] = importLines(body, module, context);
  const head: string[] = imports.length > 0 ? [HEADER, "", ...imports] : [HEADER];
  return [...head, "", "", body].join("\n");
}

export function renderInit(): string {
  return `${HEADER}\n`;
}
