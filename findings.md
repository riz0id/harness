# llm-harness review findings

Reviewed on 2026-12-03 at `main` `c37db28`, which is 23 commits ahead of `origin/main`. Nothing in the repository was changed. The stale worktrees under `.claude/worktrees/` were checked for status only.

Items 1–4 come from reading the code and the documentation of ripgrep and coreutils. The escapes were not run.

## Checks run

| Check | Command | Result |
| --- | --- | --- |
| Type check | `nix develop --command ty check` | Passed |
| Lint | `ruff check .` | Passed |
| Format | `ruff format --check .` | Passed, 78 files |
| Biome, packages | `biome check packages biome.json package.json tsconfig.base.json` | Passed, 29 files |
| Biome, root | `biome check .` | Fails with 58 errors. The diagnostics I read were all in `.claude/worktrees/typespec-parser`. |
| Lockfile | `uv lock --check` | Passed |
| Tests | `uv run --all-packages pytest` | 56 passed |
| Generated code | `nix flake check` | Passed. Only `aarch64-darwin` was checked. |

## Immediate items

### 1. The terminal can run arbitrary programs (security)

- `rg --pre COMMAND` and `rg --hostname-bin COMMAND` are plain string options in the grammar (`packages/commands/spec/rg.tsp:50`, `:319`). `rg --pre /bin/sh x notes.txt` makes ripgrep run `/bin/sh notes.txt`, which executes the file as a shell script.
- `--hostname-bin` only runs when hyperlinks are enabled, and the grammar also accepts `--hyperlink-format`. This needs confirming against ripgrep's documentation.
- Shell variables become the environment of every command (`packages/shell-lang/src/shell_lang/interpreter.py:237`). Two consequences:
  - `RIPGREP_CONFIG_PATH=cfg rg …` loads `--pre` from a config file the model can write. The grammar's `no_config` option is not forced on.
  - `PATH=. rg -z …` makes rg run a `gzip` the model wrote, because `-z` runs an external decompressor.
- The terminal starts with the whole host environment (`packages/tool-io/src/tool_io/tools/terminal.py:46`), so `echo $ANTHROPIC_API_KEY` returns the key.
- Suggested direction: remove `pre`, `pre_glob`, `hostname_bin` and `search_zip` from `rg.tsp`, always pass `--no-config`, and give commands a fixed environment instead of the host's.

### 2. Path checks cover only the operands written on the command line (security)

- With no path operands, nothing is checked. `ls`, `rg PATTERN`, `rg --files` and `grep -r PATTERN` run in the sandbox root (`packages/commands/src/commands/spec/ls/__init__.py:414`, `packages/commands/src/commands/spec/rg/__init__.py:796`). The gap is the missing operand. `rg .` is denied when the sandbox has no entries, because `.` is checked.
- Recursive options check only the directory that was named (`ls -R`, `grep -r`, `cp -r`, `chmod -R`, `rg`). An explicit entry that denies a path below that directory is not consulted. Neither are symlinks below it, which `grep -R`, `rg -L` and `cp -L` follow.
- This needs a design decision on how recursive commands treat per-path entries.

### 3. Redirections bypass the sandbox's open path (security)

- `interpreter.py:213-218` checks the redirect target, then reopens it by path with `os.open` on line 218. Rule 12 of the repo's quality skill warns against this pattern.
- The hard-link refusal in `Sandbox.open` and `Sandbox.create` (`open_regular_file` checks `st_nlink > 1`) does not apply to redirects. Example: if `a` is readable but not writable, `cp -l a out/b` followed by `cat x > out/b` truncates the shared inode, so `a` changes.
- `cat f > somedir` raises `IsADirectoryError`. `Terminal.run` catches only the declared errors, so this escapes `run` undeclared.

### 4. Glob expansion ignores the timeout (denial of service)

- Expansion runs in-process (`packages/shell-lang/src/shell_lang/expansion.py:85`, `packages/sandbox/src/sandbox/__init__.py:686`). Absolute patterns are matched as written.
- The deadline is checked only between loop iterations and while waiting on child processes. So `cat /**`, or an editor `search` with glob `/**`, walks the filesystem before the timeout can fire.

### 5. The agent loop does not exist

- `packages/harness/src/harness/__init__.py` only dispatches tool calls. Nothing in production code builds the tool set. The test finds implementations through `__subclasses__()` (`packages/harness/test/test_harness.py:120-124`).
- No production code uses `ModelClient` or `stream_message` outside `model-io`.
- `stream_message` takes no system prompt (`packages/model-io/src/model_io/client.py:48-53`).
- Tool results are unbounded. `run` returns output "in full, however long it is", and editor `search` with `limit` 0 has no limit. Only editor `read` is capped, at 256 KiB. One `cat` of a large file will overflow the context.

### 6. Test and CI gaps

- `commands` has no tests (`packages/commands/README.md:19` says so), yet every terminal command goes through its `parse_arguments` and `format_arguments` round trip. The tests execute only `cat` and `grep`. `cp` appears only in a pipeline that is refused before any stage starts.
- One round-trip loss, from reading the code and not run: `rg -uu` is emitted as `-u`, because `format_arguments` writes a boolean once.
- `ModelClient.stream_message` (the retry and interrupt logic) has no tests. The model-io tests cover config, retry and usage.
- There is no CI configuration in the repository. `nix flake check` only verifies that generated code is current (`flake.nix:42-44`).
- The Linux `openat2` branch of `open_without_symlinks` (`packages/sandbox/src/sandbox/__init__.py:106-122`) has not been run on any machine I used, which is macOS only.
- Command binaries come from the host `PATH` (`interpreter.py:199`). The dev shell does not provide `rg`. It resolves to the same `/nix/store` ripgrep path inside and outside `nix develop`, so it comes from the user's own PATH. Inside the shell, `cat`, `chmod`, `cp`, `ls`, `mv`, `stat` and `grep` resolve to GNU builds. Outside it, `cat`, `chmod`, `cp` and `stat` resolve to macOS binaries (`/bin/cat`, `/bin/chmod`, `/bin/cp`, `/usr/bin/stat`).

### 7. Docs drift

- `packages/shell-lang/README.md:6` and `README.md:21` describe a parser only. The package also has an interpreter.
- `docs/index.rst:10-12` omits `commands`, `harness` and `shell_lang`.
- `packages/model-io/README.md:52` documents `nix run .#model-io-types`, which does not exist. `model-io` is not in the emitter list in `nix/overlay.nix:15-19`, and its `spec/main.tsp` is empty.
- `packages/typespec-python-cli/README.md:15` does not mention the generated `check` and `start` methods.

### 8. Housekeeping

- `main` is 23 commits ahead of `origin/main`. Nothing since `553fc2a` is pushed.
- Three worktrees under `.claude/worktrees/` (`shell-lang`, `shell-vm`, `typespec-parser`) have uncommitted changes. Their files are what makes `biome check .` fail at the root.

## Smaller bug

- A bare assignment list (no command word) such as `A=1 B=$A` expands `$A` before the assignments take effect. `interpreter.py:178-181` evaluates every assignment against the old variables, so `B` gets the stale value or raises `UnsetVariable`. Prefix assignments before a command use the old values, as POSIX specifies, so the bug is limited to bare lists.

## Not reviewed

- The `typespec-python` rendering helpers.
- `packages/typespec-python-models/src/schema.ts`.
- The sandbox and editor tests.

## Corrections to the earlier report

These were found while writing this file and replace what the earlier report said.

- Item 2 used `rg .` as the example of an unchecked path. It is denied with no entries, because `.` is checked. The unchecked case is `rg PATTERN` with no path operand.
- Item 6 said `rg` is missing from the dev shell. It is inherited from the user's PATH and is not provided by the dev shell.
- Item 6 said the tests execute `cat`, `cp` and `grep`. `cp` never executes in the tests.
- Item 6 listed `chmod -x f` as a second lossy round trip. The grammar rejects it, and GNU chmod also reads `-x` as an option, so it is not a round-trip loss. GNU chmod has not been run to confirm this. Only `rg -uu` remains.
- The smaller bug is limited to bare assignment lists.
- Item 1's `--hostname-bin` only runs when hyperlinks are enabled.
