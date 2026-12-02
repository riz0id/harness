import { type EnumMember, getDoc, type ModelProperty } from "@typespec/compiler";
import { pyLiteral, renderEnum } from "./enums.js";
import type { Context } from "./imports.js";
import { importPython } from "./modules.js";
import { constantName } from "./text.js";

export const ACCESS_TYPE = "sandbox.spec.Access";

export function renderFieldEnum(
  ctx: Context,
  name: string,
  properties: ModelProperty[],
): string[] {
  if (!properties.length) return [];
  return [
    renderEnum(
      ctx,
      name,
      undefined,
      properties.map((property) => ({
        name: constantName(property.name),
        value: property.name,
        doc: getDoc(ctx.program, property),
        target: property,
      })),
      [],
    ),
  ];
}

export function renderAccess(
  ctx: Context,
  fieldEnum: string,
  entries: { property: ModelProperty; effect: EnumMember }[],
): string[] {
  const access = importPython(ctx, ACCESS_TYPE);
  const lines = entries.map(
    ({ property, effect }) =>
      `            ${fieldEnum}.${constantName(property.name)}: ${pyLiteral(ctx, effect)},`,
  );
  return [
    "",
    "    @staticmethod",
    `    def access() -> dict[${fieldEnum}, ${access}]:`,
    ...(lines.length
      ? ["        return {", ...lines, "        }"]
      : ["        return {}"]),
  ];
}
