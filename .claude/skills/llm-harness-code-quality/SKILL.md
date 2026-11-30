---
name: llm-harness-code-quality
description: Quality rules for code written or reviewed in llm-harness, covering Python, the TypeSpec spec files, the TypeScript emitter and docs. Use when writing, generating, refactoring or reviewing code in this repo. Each rule cites the change it came from.
---

# llm-harness code quality

These rules come from refactoring code that Claude Haiku 5.5 generated for this repo. Each rule names the example it came from. Check the example with `git show <commit>` or `git show db10b57:<path>` before applying a rule to a case the example doesn't cover.

Line numbers refer to the base commit `db10b57`, which doesn't change. Commit hashes name the change that fixed each example.

## Design

1. **Store each fact once.**
   Example: `db10b57:packages/tool-io/spec/tools/editor/read.tsp:13-14` put `@sandboxed` and `@file` on the operation. Commit `0f2a43f` replaced both with one `@effect(Access.READ)` on the field.

2. **Remove a consistency check together with the marker it polices.**
   Example: `db10b57:packages/typespec-python-models/src/emitter.ts:450` reported `missing-effect`, which is defined at `lib.ts:44`. Commit `0f2a43f` removed both.

3. **Reuse the domain's type. Don't invent a parallel enum.**
   Example: `db10b57:packages/typespec-python-models/lib/main.tsp:11,18` declared `enum Effect` next to the domain's `Access`. Commit `c5b3a40` removed `Effect`, and `packages/sandbox/spec/main.tsp` uses `valueof Access`.

4. **Model variants as one list of records, not parallel lists tagged by a string.**
   Example: `db10b57:packages/typespec-python-models/src/emitter.ts:409-410` built separate `method: "check"` and `method: "check_file"` lists. Commit `0f2a43f` replaced them with one `spec.fields` list.

5. **When removing a concept, remove every layer in one pass, including its docs.**
   Example: `withContext` appeared in `db10b57:packages/tool-io/spec/tools/editor.tsp:18`, `packages/typespec-python-models/lib/main.tsp:20`, `src/decorators.ts:24,70` and `src/lib.ts:50`. Commit `ac80945` removed it everywhere. The docstring at `db10b57:packages/sandbox/src/sandbox/glob.py:13`, which described the removed Glob behaviour, went in `0f2a43f`.

6. **Import generated or shared types from their owner. Never re-declare them.**
   Example: `db10b57:packages/sandbox/src/sandbox/access.py:8` hand-wrote `class Access(enum.Flag)`. Commit `c5b3a40` removed it, and `packages/sandbox/src/sandbox/entry.py` imports `Access` from `sandbox.spec`.

7. **Name repeated literals and magic values.**
   Example: commit `933ec4e` added `CREATE_MODE: int = 0o666` to `packages/sandbox/src/sandbox/__init__.py` and used it in the `os.open` call.

## Errors

8. **Use one shared error per distinct failure, not one per operation. Add a base class only when it has two or more members.**
   Example: `db10b57:packages/tool-io/spec/tools/editor.tsp:23,27,31,35` repeat `FileNotFoundError | PermissionError` in each operation. Commit `933ec4e` moved them to `OSError`. Commit `6036a80` merged `OffsetOutOfRange` and `SpanOutOfRange` into `OutOfRangeError`.
   Counter-example: `db10b57:packages/tool-io/spec/tools/editor/read.tsp:43` declared `model ReadError {}` with one subclass.

9. **Report bad caller input as a declared result, not a constructor exception.**
   Example: `db10b57:packages/tool-io/src/tool_io/spec/update/__init__.py:20` raised `ValueError` in `__post_init__`. Commit `31a4fc9` made it the declared `EmptyOldString` result, which `packages/tool-io/src/tool_io/tools/editor.py` raises.

10. **When an exception becomes a result, update its docs and `:raises` in the same edit.**
    Example: commit `31a4fc9` added `:raises EmptyOldString:` to the `editor.py` docstring in the same commit as the raise.

## Python I/O

11. **Return a scoped resource (a context manager), not a raw handle with "owned by the caller" docs.**
    Example: `db10b57:packages/sandbox/src/sandbox/__init__.py:413` was `open(...) -> int`, documented as caller-owned at `:431`. Commit `933ec4e` made it a `@contextmanager` that yields the descriptor.
    Exception: the internal `open_regular_file` helper still returns a raw descriptor. Its caller wraps the descriptor in `track_descriptor`, so the rule covers public APIs.

12. **Check, then act on the same handle. Don't re-resolve the path after the check.**
    Example: `db10b57:packages/tool-io/src/tool_io/tools/editor.py:134,141,172` used `arguments.path.read_bytes()` and `write_bytes()`. Commit `933ec4e` switched to `self.sandbox.open_read_write(...)`.

13. **Don't let one unreadable item abort a batch when the API can report it.**
    Example: the search loop at `db10b57:packages/tool-io/src/tool_io/tools/editor.py:255-256` caught only `UnicodeDecodeError`, so one `PermissionError` aborted the whole search. Commit `933ec4e` added an `except PermissionError` that appends the path to `denied`.

## Python types and tests

14. **Read the installed declaration before subscripting a class or alias.**
    Example: `db10b57:packages/model-io/src/model_io/client.py:31` used `ParsedMessageStreamEvent[None]`. The installed `anthropic/lib/streaming/_types.py:127` declares it as a plain `Annotated[...]` with no type parameter. Commit `33cf399` fixed it. `ty check` passed before the fix, so a clean type check doesn't rule this out.

15. **Hypothesis generators draw from named valid members, not raw integer ranges.**
    Example: `db10b57:packages/sandbox/test/test_sandbox.py:12` used `st.builds(Access, st.integers(0, 7))`, which produces bit patterns with no name. Commit `933ec4e` switched to `st.sampled_from([Access.READ, Access.WRITE, Access.EXECUTE])`.

16. **Assert observable behaviour, not equality of internal containers.**
    Example: `db10b57:packages/sandbox/test/test_sandbox.py:127` compared two internal tries built from different lists. Commit `933ec4e` asserts `sandbox[last.path] == last.access` instead.

## Docs and lint

17. **Remove f-strings without placeholders, and keep generated imports sorted.**
    Example: commit `31a4fc9` added `return f"old_string must not be empty"` to `packages/tool-io/src/tool_io/spec/update/__init__.py` (ruff F541). Nine generated `spec/*/__init__.py` files also fail ruff I001 on import order.

18. **Docstrings describe current behaviour. Use `:yields:` and `:ytype:` for generators.**
    Example: the `glob.py` docstring at `db10b57:packages/sandbox/src/sandbox/glob.py:13` described Glob normalization that commit `0f2a43f` removed. The context-manager methods in `packages/sandbox/src/sandbox/__init__.py` document `:yields:` and `:ytype:`.

19. **No self-links in headings. Keep one link-definition block at the top. No leading blank line.**
    Example: the link block is at `packages/model-io/README.md:1-4`.
    Counter-examples still present: `packages/sandbox/README.md` has the heading `# [`sandbox`](./.)`, and `packages/typespec-python-models/README.md` starts with a blank line.
