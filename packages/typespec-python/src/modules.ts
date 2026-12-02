import { existsSync, readFileSync } from "node:fs";
import {
  getDirectoryPath,
  getRelativePathFromDirectory,
  getSourceLocation,
  joinPaths,
  type Program,
  resolvePath,
  type Type,
} from "@typespec/compiler";
import { addImport, type Context, renderImports } from "./imports.js";
import { reportDiagnostic } from "./lib.js";

export interface Source {
  module: string;
  external: boolean;
}

const GENERATED_HEADER = "# Generated from TypeSpec. Do not edit.";

export function specPath(
  emitterOutputDir: string,
  module: string,
  file: string,
): string {
  return resolvePath(emitterOutputDir, "spec", ...modulePath(module), file);
}

export function renderModule(ctx: Context, blocks: string[]): string {
  const preamble = [GENERATED_HEADER, renderImports(ctx)].filter(Boolean).join("\n\n");
  return `${[preamble, ...blocks].filter(Boolean).join("\n\n\n")}\n`;
}

export function relativeImport(ctx: Context, module: string): string {
  const from = modulePath(ctx.module);
  const to = modulePath(module);
  let shared = 0;
  while (shared < from.length && shared < to.length && from[shared] === to[shared])
    shared++;
  return ".".repeat(from.length - shared + 1) + to.slice(shared).join(".");
}

export function entryFile(program: Program): string | undefined {
  for (const [path, script] of program.sourceFiles) {
    if (program.getSourceFileLocationContext(script.file).type === "project")
      return path;
  }
  return undefined;
}

function moduleName(root: string, path: string): string {
  return getRelativePathFromDirectory(root, path, false)
    .replace(/\.tsp$/, "")
    .split("/")
    .join(".");
}

export function modulePath(module: string): string[] {
  return module ? module.split(".") : [];
}

export function ownModule(program: Program, path: string): string {
  const entry = entryFile(program);
  return entry === undefined || path === entry
    ? ""
    : moduleName(getDirectoryPath(entry), path);
}

export function isOwnFile(program: Program, path: string): boolean {
  const script = program.sourceFiles.get(path);
  return (
    script !== undefined &&
    program.getSourceFileLocationContext(script.file).type === "project"
  );
}

export function sourceOf(program: Program, type: Type): Source {
  const path = getSourceLocation(type).file.path;
  if (isOwnFile(program, path))
    return { module: ownModule(program, path), external: false };
  const root = packageRoot(path);
  const python =
    root === undefined ? undefined : pythonModule(joinPaths(root, "pyproject.toml"));
  if (root === undefined || python === undefined) {
    reportDiagnostic(program, {
      code: "missing-python-module",
      format: { path },
      target: type,
    });
    return { module: moduleName(getDirectoryPath(path), path), external: true };
  }
  const spec =
    path === joinPaths(root, "spec", "main.tsp")
      ? ""
      : `.${moduleName(joinPaths(root, "spec"), path)}`;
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
  return section
    ? /^name\s*=\s*"([^"]+)"/m.exec(section[1])?.[1].replace(/[-.]/g, "_")
    : undefined;
}

export function named(ctx: Context, type: Type, name: string): string {
  const source = sourceOf(ctx.program, type);
  if (source.external) addImport(ctx, source.module, name);
  else if (source.module !== ctx.module)
    addImport(ctx, relativeImport(ctx, source.module), name);
  return name;
}

export function importPython(ctx: Context, python: string): string {
  const dot = python.lastIndexOf(".");
  if (python.slice(0, dot) !== "builtins")
    addImport(ctx, python.slice(0, dot), python.slice(dot + 1));
  return python.slice(dot + 1);
}
