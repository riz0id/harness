# LLM Harness Requirements

Features a single-executable LLM harness needs to support, grouped by area and ordered roughly by build priority.

## 1. Model I/O
- Messages API client with streaming (SSE), retries, and backoff on rate-limit, overload and server errors
- API key and endpoint configuration from env vars or a config file
- Model selection at startup, fixed for the rest of the session
- Handling for every stop reason: `tool_use`, `end_turn`, `max_tokens` (continue or surface), `stop_sequence`, `refusal`, `pause_turn` (resend)
- Token usage and cost tracking per turn and per session, including cache read/write tokens
- Request cancellation, so Ctrl-C aborts the current turn without killing the session

## 2. Agent loop
- A tool-use loop: append the assistant turn unchanged, then one user message holding all `tool_result` blocks matched by `tool_use_id`
- Parallel execution of independent tool calls within a turn
- Tool errors returned to the model as `is_error` results instead of crashing
- An iteration cap as a safety net
- User interjection between turns

## 3. Built-in tools
- File read with line ranges and size limits
- File write
- File edit by exact string replacement that rejects ambiguous matches; can use the trained-in `text_editor` schema
- Shell execution with timeout, output truncation and background mode; can use the trained-in `bash` schema
- Search: glob/find and grep
- Optional server-side tools enabled by flag: `web_search`, `web_fetch`

## 4. Context management
- Token counting against the model's context window, with a reserved buffer
- Auto-compaction near the threshold, run as a cache-safe fork that reuses the parent's exact prefix with the compaction prompt appended, and producing a summary under fixed headings
- Manual compaction command
- Clearing of stale tool results before full compaction
- Truncation of oversized tool output, with a pointer to the full content on disk

## 5. Prompt caching discipline
- Deterministic request assembly in a fixed order: static system prompt and tools, then project instructions, then session context, then messages
- `cache_control` breakpoints at the boundaries between those layers
- Mid-session state changes (date, mode, changed files) injected as reminder blocks in messages, never as system prompt edits
- A tool set fixed for the life of the session
- Cache hit rate shown in the status line or debug output

## 6. Project context
- Discovery and loading of `AGENTS.md`/`CLAUDE.md`-style instruction files (global, project, and nested directories)
- Environment snapshot at startup: working directory, platform, git status
- Persistent memory directory the agent can read and write

## 7. Permissions and safety
- Permission modes: ask, auto-accept edits, read-only/plan, and bypass
- Allow/deny rules by tool and argument pattern (e.g. `bash(git status)`), stored in a config file
- Interactive approval prompts with "always allow" persisted to config
- Sandboxing for shell and file access: confine writes to the workspace, with optional network restriction (macOS `sandbox-exec`, Linux namespaces/bwrap)
- Path guards against writing outside allowed roots

## 8. Hooks and extensibility
- Pre-tool-use hooks that can approve, deny or modify a call
- Post-tool-use hooks
- Hooks for prompt submit, session start/stop and pre-compaction
- Hooks run as external commands with JSON on stdin/stdout, so they work from a single binary

## 9. Sessions
- Append-only session log (JSONL) on disk
- Resume and continue the last session, plus a session picker
- Fork and rewind to an earlier message
- File checkpoints so a rewind also restores code

## 10. Sub-agents
- An `Agent` tool that spawns a child loop with a fresh context, a restricted tool set and optionally a different model, returning only a summary
- Parallel sub-agents
- Agent definitions loaded from config files

## 11. Modes as tools
- Plan mode via `EnterPlanMode`/`ExitPlanMode` tools plus a reminder message, not by swapping the tool set
- A todo/task-list tool for multi-step work

## 12. MCP client
- stdio and HTTP transports
- Server config file
- Deferred tool loading: list name-only stubs in a fixed order and fetch the full schema through a tool-search tool
- Prefixed tool names to avoid collisions

## 13. Skills and commands
- Skill discovery from `SKILL.md` directories, listed in a catalogue and loaded only when invoked
- Slash commands: built-ins (`/clear`, `/compact`, `/resume`, `/model`, `/help`, `/cost`) and user-defined ones from markdown files

## 14. User interface
- Interactive TUI: streaming output, markdown rendering, diff display for edits, approval dialogs, multiline input, history, status line (model, tokens, cost, cache)
- Headless mode with a prompt flag, plain text or JSON/stream-JSON output, and an exit code for scripting and CI
- `!` prefix to run a shell command directly
- One runtime behind both the TUI and headless mode

## 15. Configuration and diagnostics
- Layered settings: global, then project, then local, then CLI flags
- Debug and verbose logging, with a full request/response dump option
- Version and update check
- A diagnostics command to check config, API key and MCP connections

## 16. Distribution
- One statically linked binary per platform (macOS arm64/x86_64, Linux) with no runtime dependencies
- Shell completions

## Minimum viable cut
Sections 1–3, compaction and caching discipline from 4–5, instruction-file loading from 6, ask/allow permissions from 7, resume from 9, and both modes from 14. Everything else can come after that core works.
