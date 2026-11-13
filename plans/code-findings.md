# Code Findings

Findings from a full read of the working tree on 2026-11-12: every source, spec, config, plan and test file.

Nothing was run and no tests were executed. The findings come from reading the code, plus the installed `anthropic` SDK, `rosetree`, `pygtrie` and stdlib `posixpath` sources. Git is denied by `.claude/settings.json`, so history and tracked state were not checked.

## Bugs

1. **Raw `OSError`s escape the sandbox check.** `resolve_path` (`packages/sandbox/src/sandbox/__init__.py:79`) only translates `ELOOP`. With `ALLOW_MISSING`, `realpath` still raises `NotADirectoryError` (e.g. `README.md/x`) and `PermissionError`. `check_file` calls `self.check` outside its `try` (`:334`), and the generated wrappers call `check_file` outside theirs (`packages/tool-io/src/tool_io/spec/editor/__init__.py:52`). So `read`/`update`/`write` raise an undeclared builtin exception instead of `FileNotFound`/`Denied`.

2. **Entries reached through a symlink never match, so deny entries fail open.** Entry paths are normalized lexically (`packages/sandbox/src/sandbox/entry.py:37`), but `check` looks up the symlink-resolved path. With `DirectoryEntry(root, READ)` plus `FileEntry("link/secret", NONE)`, where `link` is a symlink, the file inherits READ. The same happens for an absolute entry spelled through `/tmp` on macOS.

## Sandbox gaps

4. **`update` needs only WRITE but reads the file.** The `replacements` count tells a write-only caller whether a string occurs in the file.

5. **`expand` is all-or-nothing** (`packages/sandbox/src/sandbox/__init__.py:470`). One denied match fails the whole search and lists the denied paths, so a broad glob cannot search around a denied subtree. This is documented behaviour, but worth a deliberate decision.

6. **Glob and path policies differ.** `check_file` rejects any glob outside `root`, while paths outside `root` are allowed when entries grant them. The absolute-glob check is also a case-sensitive lexical compare, even on a case-folding volume.

7. **`SymlinkEntry.target` is never read.** Because `check` resolves symlinks before lookup, a `SymlinkEntry` can only match through direct `allows`/`[]` calls.

## Spec and implementation mismatches

8. **`update` replaces every occurrence and returns `replacements=0` as success** (`packages/tool-io/src/tool_io/tools/editor.py:120-127`). `plans/llm-harness-requirements.md:23` asks for a replacement that "rejects ambiguous matches", and there is no not-found error.

9. **`write` raises a builtin `NotADirectoryError`** (`packages/tool-io/src/tool_io/tools/editor.py:165`) that is not in the operation's return union in `packages/tool-io/spec/tools/editor.tsp:31`.

10. **`search` can raise an undeclared `FileNotFound`.** The emitter adds that handler for any `@file` field (`packages/typespec-python-models/src/emitter.ts:431`), but `search` does not declare it. `@file` on a `Glob` only means "does not escape root", which is not what the decorator's description says.

11. **`total_lines` means two things.** It is lines returned in `ReadResult` and lines in the whole file in `OffsetOutOfRange`. In `ReadResult` it also duplicates `end_line - start_line`.

12. **Two error messages read badly to the model.** `NoChange` prints `"{text} are the same"`, and its `text` doc is copied from `new_string` (`packages/tool-io/spec/tools/update.tsp:37-39`). `Denied` prints a list repr: `access to [PosixPath('…')] is denied`.

13. **`Denied`/`FileNotFound` carry inconsistent paths.** `check` and `open` report the caller's path, `check_file` reports the resolved one, and the `.tsp` docs say "resolved against the workspace root".

14. **`UsageTotals.cost` ignores web search and fetch requests** (`packages/model-io/src/model_io/usage.py:85`). Cost is silently low when they are non-zero; the model-io plan says cost is `None` rather than a guess.

## Robustness

17. **Mid-stream transport errors bypass retry and `StreamInterrupted`.** The SDK re-raises body-iteration errors unwrapped (`anthropic/_streaming.py:249`), so a dropped connection surfaces as a raw `httpx2` exception rather than an `APIError` (`packages/model-io/src/model_io/client.py:69,86`).

18. **Tool output and input are unbounded in places.**
    - `search` has no cap when `limit` is absent, and keeps scanning a file after the limit is passed.
    - `read` loads a whole line before cutting it to 2000 characters, so a huge single-line file is read whole.
    - `update` has no size limit.

19. **`search` runs a model-supplied regex with no timeout**, so a catastrophic-backtracking pattern hangs the harness.

20. **`search` skips dotfiles and dot-directories** (`iglob` default); the tool doc does not say so.

21. **`write` and `update` truncate in place**, so a crash mid-write loses the file.

22. **Generated errors are `eq=True` dataclasses.** They are unhashable, have empty `args`, and cannot be pickled (`cls()` is missing its required fields). The hand-written model-io errors have the same shape.

24. **`Sandbox(root)` fails on a missing root only on macOS**, because of the `pathconf` call (`packages/sandbox/src/sandbox/__init__.py:192`).

## Dead code and structure

26. **`packages/sandbox/src/sandbox/path.py` is unused.** Its `normalize_path` shares a name with a different function in `sandbox/__init__.py`.

28. **A `None` payload is indistinguishable from no payload**, so `map` to `None` deletes paths. This is noted as open in `plans/add-tests-for-sandbox-tree.md`.

29. **The emitter hardcodes `sandbox.spec.Denied`, `FileNotFound`, `.check` and `.check_file`** (`packages/typespec-python-models/src/emitter.ts:407,419`), so `@withContext` only works with a sandbox.

## Tests

31. **`Sandbox`, all of `tool-io` and all of `model-io` have no tests.** The `test/` directories for `tool-io` and `model-io` are empty. The only suite covers `sandbox.tree`, the part nothing else uses.

32. **`packages/sandbox/test/test_tree.py:24` draws keys with `st.randoms(use_true_random=True)`.** Those values sit outside Hypothesis's control, so failures do not shrink or replay from the example database.

33. **The equality test's model is itself order-sensitive** (`denote`), so it passes without checking the order-insensitivity the docstring claims.
