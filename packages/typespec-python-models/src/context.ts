import { getTypeName, type DiagnosticTarget, type Program, type Type } from "@typespec/compiler";
import { reportDiagnostic } from "./lib.js";

export interface Context {
  program: Program;
  imports: Map<string, Set<string>>;
  module: string;
}

const KEYWORDS = new Set([
  "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class",
  "continue", "def", "del", "elif", "else", "except", "finally", "for", "from",
  "global", "if", "import", "in", "is", "lambda", "nonlocal", "not", "or", "pass",
  "raise", "return", "try", "while", "with", "yield",
]);

export function addImport(ctx: Context, module: string, name?: string): void {
  const names = ctx.imports.get(module) ?? new Set<string>();
  if (name) names.add(name);
  ctx.imports.set(module, names);
}

export function renderImports(ctx: Context): string {
  return [...ctx.imports]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([module, names]) => (names.size ? `from ${module} import ${[...names].sort().join(", ")}` : `import ${module}`))
    .join("\n");
}

export function checkIdentifier(ctx: Context, name: string, target: DiagnosticTarget): void {
  if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name) || KEYWORDS.has(name)) {
    reportDiagnostic(ctx.program, { code: "invalid-identifier", format: { name }, target });
  }
}

export function anonymous(ctx: Context, type: Type): string {
  reportDiagnostic(ctx.program, { code: "anonymous-type", format: { name: getTypeName(type) }, target: type });
  return "object";
}

export function unsupported(ctx: Context, type: Type): string {
  reportDiagnostic(ctx.program, { code: "unsupported-type", format: { name: getTypeName(type) }, target: type });
  return "object";
}
