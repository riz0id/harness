import { emitFile, resolvePath, type EmitContext } from "@typespec/compiler";
import { buildModules } from "./ir.js";
import { renderInit, renderModule } from "./python.js";

export { $decorators } from "./decorators.js";
export { $lib } from "./lib.js";

export async function $onEmit(context: EmitContext): Promise<void> {
  const { modules, declaredIn } = buildModules(context.program);
  await emitFile(context.program, {
    path: resolvePath(context.emitterOutputDir, "__init__.py"),
    content: renderInit(),
  });
  for (const module of modules) {
    await emitFile(context.program, {
      path: resolvePath(context.emitterOutputDir, `${module.name}.py`),
      content: renderModule(module, declaredIn),
    });
  }
}
