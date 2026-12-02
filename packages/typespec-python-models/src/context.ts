import { getTypeName, type Type } from "@typespec/compiler";
import type { Context } from "typespec-python";
import { reportDiagnostic } from "./lib.js";

export function unsupported(ctx: Context, type: Type): string {
  reportDiagnostic(ctx.program, {
    code: "unsupported-type",
    format: { name: getTypeName(type) },
    target: type,
  });
  return "object";
}
