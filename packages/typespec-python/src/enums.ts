import {
  type BooleanLiteral,
  type Enum,
  type EnumMember,
  getDoc,
  type NumericLiteral,
  type StringLiteral,
  type Type,
  type Union,
} from "@typespec/compiler";
import { addImport, type Context, checkIdentifier } from "./imports.js";
import { importPython, named } from "./modules.js";
import { constantName, docLines, pyPrimitive, renderClass } from "./text.js";
import { getPythonType, isFlag } from "./typespec.js";

const FLAG_TYPE = "enum.Flag";

export interface EnumMemberSpec {
  name: string;
  value: string | number;
  doc: string | undefined;
  target: Type;
}

export type LiteralType = StringLiteral | NumericLiteral | BooleanLiteral | EnumMember;

export function renderEnum(
  ctx: Context,
  name: string,
  doc: string | undefined,
  members: EnumMemberSpec[],
  bases: string[],
): string {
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
  return renderClass(
    `class ${name}(${bases.length ? bases.join(", ") : inferred}):`,
    body,
  );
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
  const spread = (type.node?.members ?? []).flatMap((member) => {
    if (!("target" in member)) return [];
    const target = ctx.program.checker.getTypeForNode(member.target);
    return target.kind === "Enum" && getPythonType(ctx.program, target) !== undefined
      ? [enumName(ctx, target)]
      : [];
  });
  return isFlag(ctx.program, type) ? [importPython(ctx, FLAG_TYPE), ...spread] : spread;
}

export function unionEnumMembers(
  ctx: Context,
  union: Union,
): EnumMemberSpec[] | undefined {
  const members: EnumMemberSpec[] = [];
  for (const variant of union.variants.values()) {
    const type = variant.type;
    if (
      type.kind !== "String" &&
      !(type.kind === "Number" && type.numericValue.isInteger)
    )
      return undefined;
    members.push({
      name: constantName(
        typeof variant.name === "string" ? variant.name : String(type.value),
      ),
      value: type.value,
      doc: getDoc(ctx.program, variant),
      target: variant,
    });
  }
  return new Set(members.map((m) => typeof m.value)).size === 1 ? members : undefined;
}

export function enumName(ctx: Context, type: Enum): string {
  const python = getPythonType(ctx.program, type);
  return python === undefined ? named(ctx, type, type.name) : importPython(ctx, python);
}

export function pyLiteral(ctx: Context, type: LiteralType): string {
  return type.kind === "EnumMember"
    ? `${enumName(ctx, type.enum)}.${constantName(type.name)}`
    : pyPrimitive(type.value);
}
