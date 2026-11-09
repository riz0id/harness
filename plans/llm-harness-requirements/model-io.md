# Model I/O Requirements

Components and requirements for a minimal implementation of section 1, "Model I/O", of `plans/llm-harness-requirements.md`.

## Scope

Model I/O covers one request/response exchange with the Messages API: sending the request, streaming the response, retrying when the failure is transient, reporting why the model stopped, and counting tokens and cost. It does not own the conversation history, tool execution or the decision of what to send next. Those belong to the agent loop (section 2), which calls into this package.

## Package layout

- One uv workspace package, `packages/model-io`, importable as `model_io`, following the `packages/sandbox` layout (`src/model_io`, `test/`, `uv_build` backend, `requires-python = ">=3.14"`).
- Type-checked by `ty` from the repository root; `packages/model-io/src` is in the ty `root`.
- Async-first public API built on `asyncio`.
- The official `anthropic` SDK is the only runtime dependency. It provides the HTTP transport, Server-Sent Events parsing, stream assembly and the typed request, response and stream event models. Model I/O does not reimplement any of these.
- Request, response and stream event types are the SDK's own, from `anthropic.types` and `anthropic.lib.streaming`, used directly rather than wrapped or redefined.
- Modules:
  - `config`: connection settings
  - `model`: model selection
  - `client`: the SDK client and the public `stream_message` entry point
  - `retry`: retry classification, backoff and the `Retrying` event
  - `stop`: stop-reason classification
  - `usage`: token and cost accounting
  - `errors`: errors specific to the harness

## Components

### 1. Configuration (`config`)
- A `ClientConfig` dataclass (keyword-only) holding:
  - `api_key`, excluded from `repr`
  - `base_url`, default `https://api.anthropic.com`
  - `betas`, the `anthropic-beta` values, default an empty list
  - `timeout`, an `anthropic.Timeout`; the caller sets connect, read, write and pool timeouts through it
  - `retry_policy`, a `RetryPolicy` (see section 4) that carries the retry limit and backoff settings
- `ClientConfig.resolve(path=None, *, api_key, base_url, betas, timeout, retry_policy)` builds a `ClientConfig`. Every keyword argument defaults to `None`, meaning "not given", so an explicit empty `betas` list still counts as given.
- Resolution order, highest first:

  | Setting | Sources |
  | --- | --- |
  | `api_key` | argument, `ANTHROPIC_API_KEY`, file |
  | `base_url` | argument, `ANTHROPIC_BASE_URL`, file, then the field default |
  | `betas` | argument, file, then `[]` |
  | `timeout` | argument, then the file's `[timeout]` table |
  | `retry_policy` | argument, then the file's `[retry]` table |
- The config file is a TOML file whose path is passed in by the caller. Model I/O does not search the filesystem for settings; layered settings are section 15's job. With no path, no file is read. A path that does not exist raises `FileNotFoundError`.
- Every key in the file is optional:

  ```toml
  api_key = "..."
  base_url = "https://api.anthropic.com"
  betas = ["..."]

  [timeout]
  connect = 5.0
  read = 600.0
  write = 600.0
  pool = 600.0

  [retry]
  retry_limit = 2
  base_delay = 0.5
  max_delay = 8.0
  retryable_status_codes = [408, 409, 429, 500, 502, 503, 504, 529]
  retryable_error_types = ["overloaded_error", "api_error"]
  ```
- Missing `[timeout]` parts take the matching part of the SDK's `anthropic.DEFAULT_TIMEOUT`. A missing `retry_limit` is the SDK's `anthropic.DEFAULT_MAX_RETRIES`, and the other `[retry]` keys keep `RetryPolicy`'s field defaults. No default values are copied into model I/O.
- Every value is type-checked with `isinstance`. Timeouts and delays accept TOML integers or floats. A wrong type raises `ConfigError`.
- An unknown key at any level (top level, `[timeout]` or `[retry]`) raises `ConfigError(setting, "a known setting", "unknown")`, so a typo fails at startup instead of silently using a default.
- The `[timeout]` and `[retry]` tables are validated even when an explicit `timeout` or `retry_policy` argument overrides them, so a malformed file always fails.
- Startup fails with a `ConfigError` when no API key resolves.
- The API key never appears in `repr`, logs or error messages.

### 2. Model selection (`model`)
- The model ID is part of an immutable `ModelSpec` (frozen, keyword-only dataclass) holding:
  - `model`, the model ID
  - `max_tokens`
  - `context_window`, an `int` with default `200_000`
- The caller creates one `ModelSpec` at startup and passes it to every call. Nothing in the package changes it mid-session, which keeps the prompt cache valid.
- Sub-agents get a different model by being given a separate `ModelSpec`, not by mutating the existing one.

### 3. Client (`client`)
- `ModelClient` subclasses `anthropic.AsyncAnthropic` and is constructed from a `ClientConfig`. It inherits the SDK's async context manager, which closes the client.
- The `anthropic-beta` header is sent, comma-joined, only when `betas` is non-empty.
- The SDK's own retries are disabled (`max_retries=0` is passed to the SDK), so retrying is governed only by `retry`. `ModelClient` takes its `RetryPolicy` from `ClientConfig.retry_policy` and stores it as `self.retry_policy`.
- `ModelClient` owns the session's `UsageLedger`, created empty in `__init__` as `self.ledger`. Callers read totals and cost from `client.ledger`.
- `stream_message(messages: Iterable[MessageParam], model: ModelSpec) -> AsyncIterator[StreamEvent]` is the harness's entry point. `model` and `max_tokens` come from the `ModelSpec`.
- The SDK methods inherited by `ModelClient` (such as `messages.create` and `messages.stream`) remain callable, but they bypass `retry` and the ledger.
- The inherited `copy()` and `with_options()` raise `TypeError`, because `ModelClient.__init__` takes a `ClientConfig`. A different configuration means building a new `ModelClient`.
- `messages` is copied into a list once, before the first attempt, so a one-shot iterator can be resent on retry.
- `StreamEvent` is `ParsedMessageStreamEvent[None] | Retrying | MessageComplete`.
- Every SDK stream event is passed to the caller for live rendering.
- `MessageComplete` is yielded last and carries the final `anthropic.types.Message` and the response's `request_id` (`str | None`, as the SDK reports it).
- Round-tripping holds: the content of an assistant `Message` can be sent back unchanged as the assistant turn of the next request, including thinking signatures and block types the harness does not handle itself.
- The `request-id` of each response is kept for diagnosis:
  - on results, as `MessageComplete.request_id`
  - on SDK errors, as the `APIStatusError`'s own `request_id`
  - on `StreamInterrupted` and `RetriesExhausted`, through the chained SDK error in `__cause__`. These errors have no `request_id` field of their own.
  - A connection or timeout error never reached a response, so it has no `request-id`.
- There is no dump hook. The request/response dump in section 15 is built from the request the caller sends, the `StreamEvent`s it receives and the SDK's `anthropic` logger at `DEBUG`.

### 4. Retries and backoff (`retry`)
- `RetryPolicy` is a keyword-only dataclass holding the retry settings as fields:
  - `retry_limit: int`, the maximum number of retries (required)
  - `base_delay: float = 0.5` and `max_delay: float = 8.0`, matching the SDK's own defaults
  - `retryable_status_codes: frozenset[int]`, default 408, 409, 429, 500, 502, 503, 504 and 529
  - `retryable_error_types: frozenset[str]`, default `overloaded_error` and `api_error`
- `RetryPolicy.is_retryable(error)` decides which failures are retried:
  - `anthropic.APIConnectionError`, which includes `APITimeoutError`
  - `anthropic.APIStatusError` whose status code is in `retryable_status_codes`
  - `anthropic.APIStatusError` whose `type` is in `retryable_error_types`. This is how the SDK raises an `error` event that arrives inside the stream: the status code is the stream's 200 and the error kind is in `type`.
- All other API errors are re-raised unchanged.
- `RetryPolicy.delay(error, attempt)` takes the delay from the `retry-after` header, in seconds, capped at `max_delay`, when present. Otherwise it is exponential backoff with full jitter: a random delay between 0 and `min(max_delay, base_delay * 2 ** (attempt - 1))`.
- When `retry_limit` retries are used up, `RetriesExhausted` is raised, chained from the last error. With `retry_limit` set to 0, a retryable error is re-raised unchanged; `RetriesExhausted` is raised only once at least one retry has been used.
- Content has started once a `content_block_start` event has been passed to the caller. A failure after that is not retried. It is raised as `StreamInterrupted` carrying the partial message, chained from the SDK error, and the caller decides what to do.
- A failure before content has started is retried in full, so a `message_start` event already passed to the caller is sent again by the next attempt.
- Each retry yields a `Retrying` event, a keyword-only dataclass with `attempt`, `delay` and `reason` (the SDK `APIError`), so the UI can show it.

### 5. Stop-reason handling (`stop`)
- Outcomes are the SDK's own `StopReason` values on `Message.stop_reason`; model I/O defines no outcome type. The agent loop handles every value in a `match`, so there is no implicit fallthrough. The matched sequence is `Message.stop_sequence` and refusal details are `Message.stop_details`.

  | `stop_reason` | Outcome |
  | --- | --- |
  | `end_turn` | turn finished |
  | `tool_use` | run the tools and continue |
  | `stop_sequence` | turn finished; the matched sequence is exposed |
  | `max_tokens` | truncated; surfaced to the caller |
  | `pause_turn` | resend the conversation with this assistant turn appended |
  | `refusal` | surface to the user, no retry |
  | `model_context_window_exceeded` | context full; hand off to compaction |
  | unknown value | surfaced as `unknown`, carrying the raw string, by the agent loop's final `case str()` |
- `resume_paused(request, message)` handles `pause_turn`: it appends the assistant content unchanged, with no extra user message, and returns a new request rather than mutating the old one.
- `max_tokens` continuation is not supported. It would end the request with an assistant message (a prefill), which current models reject with a 400.

### 6. Usage and cost (`usage`)
- Token counts come from the SDK's `Usage` on each `Message`.
- `UsageTotals` holds the counts taken from a `Usage`:
  - `input_tokens`
  - `output_tokens`
  - `cache_read_tokens`
  - `cache_write_tokens: Counter[timedelta]`, cache-write tokens keyed by cache lifetime
  - `cache_write_unattributed_tokens: int`, cache-write tokens with no known lifetime
  - `web_search_requests` and `web_fetch_requests`, the server tool use counts
- Lifetimes are never named in code. `from_usage` reads every `cache_creation` field matching `ephemeral_<n><s|m|h|d>_input_tokens` and turns it into a `timedelta` key, which includes fields the API sends that the SDK has not declared yet. Zero counts are dropped.
- Unattributed tokens are `cache_creation_input_tokens` minus the sum of the lifetime breakdown. The prompt-caching docs state that the total equals the sum of the `cache_creation` values, so this is 0 when the breakdown is present and the whole total when `cache_creation` is null.
- `UsageTotals` instances add together with `+`, field by field.
- `sum_usages(usages)` turns any iterable of `Usage` into one `UsageTotals`.
- `UsageLedger` stores each turn's `Usage` in `turns: dict[str, list[Usage]]`, keyed by model ID. `record(model, usage)` appends a turn, and `totals` gives the session totals through `sum_usages`. Each `Usage` in the lists is a per-turn value.
- `stream_message` records one ledger entry per attempt that reached `message_start`, keyed by the served model (`Message.model`), from the SDK's running message snapshot. This includes completed turns, retried attempts, interrupted streams and cancelled turns. An attempt that failed before `message_start` returned no usage and is not recorded.
- Cache hit rate (`UsageTotals.cache_hit_rate`) is cache-read tokens divided by all input tokens (uncached, cache-write by lifetime, unattributed cache-write and cache-read). It is `0.0` when there are no input tokens.
- Cost comes from a pricing table passed in by the caller, a `dict[str, ModelPricing]` keyed by model ID. `ModelPricing` holds per-million-token `Decimal` rates: `input`, `output`, `cache_read`, and `cache_write: dict[timedelta, Decimal]` keyed by lifetime. No prices are hardcoded.
- Cost is `None` ("unknown"), never zero or a guess, when any of these hold:
  - a model in the ledger is missing from the pricing table
  - any cache-write tokens are unattributed
  - a lifetime with tokens has no price in `cache_write`
- `UsageLedger.cost` prices each model's summed totals.
- Exact `Decimal` arithmetic for cost.

### 7. Cancellation
- Cancelling the task that iterates `stream_message`, through standard `asyncio` cancellation, closes the HTTP response promptly and raises `CancelledError` to the caller.
- The client stays usable after a cancel.
- Before the error propagates, the usage seen so far is recorded on the ledger. Output tokens are reported in the final `message_delta`, so a turn cancelled mid-content records only the output count from `message_start` and undercounts its output tokens. Input and cache counts are complete.
- The partial content is not stored by model I/O. The caller already received every event before the cancel.
- A cancelled turn never yields a `MessageComplete`, so the caller cannot accidentally append a half-finished assistant turn to history.
- Signal handling (Ctrl-C) belongs to the UI layer. It maps the signal to task cancellation; model I/O installs no signal handlers.

### 8. Errors (`errors`)
- API, connection and timeout errors are the SDK's own exceptions (`anthropic.APIStatusError` and its subclasses, `anthropic.APIConnectionError`, `anthropic.APITimeoutError`), raised unwrapped. They carry the HTTP status, the API error body and the `request-id`.
- Model I/O defines only the errors the SDK has no equivalent for, under one base `ModelIOError`:
  - `ConfigError`, with three fields: `setting` (such as `api_key` or `timeout.connect`), `expected` (the expected type name) and `found` (the type name found, `NoneType` when missing). It records type names, never values, so the API key cannot appear in it. It also reports unknown settings, with `expected` set to `"a known setting"` and `found` set to `"unknown"`.
  - `StreamInterrupted`, with one field, `partial: Message`
  - `RetriesExhausted`, with one field, `attempts: int`
- Each error is a dataclass holding its data as fields, and its `__str__` builds the message from those fields. The dataclasses are not frozen, because `raise ... from` must be able to set `__cause__`.

## Out of scope for the minimal cut
- Request parameters beyond `model`, `max_tokens` and `messages`, such as `system`, `tools`, `thinking` and `stop_sequences`. They are added when the agent loop (section 2) needs them.
- Non-streaming requests and the token-counting endpoint (section 4 can add them)
- Message Batches, Files API and model listing
- Other providers (Bedrock, Vertex) and other auth schemes
- Prompt assembly order and `cache_control` placement policy (section 5); this package only sends what it is given
