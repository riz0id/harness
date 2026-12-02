export function pyPrimitive(value: string | number | boolean): string {
  if (typeof value === "string") return JSON.stringify(value);
  if (typeof value === "boolean") return value ? "True" : "False";
  return String(value);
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
  const lines = text
    .split("\n")
    .map((line, i) => (i && line ? `${indent}${line}` : line));
  return [`${indent}"""${lines.join("\n")}"""`];
}

export function renderClass(header: string, body: string[]): string {
  return [header, ...(body.length ? body : ["    pass"])].join("\n");
}
