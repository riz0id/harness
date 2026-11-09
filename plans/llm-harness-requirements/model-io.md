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
  - `max_retries`, the harness's maximum retry count
- Resolution order, highest first: explicit arguments, then environment variables (`ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`), then a config file.
- The config file is a TOML file whose path is passed in by the caller. Model I/O does not search the filesystem for settings; layered settings are section 15's job.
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
- The SDK's own retries are disabled (`max_retries=0` is passed to the SDK), so retrying is governed only by `retry`. The harness limit from `ClientConfig.max_retries` is stored as `retry_limit`, because the SDK owns the `max_retries` attribute.
- `stream_message(messages: Iterable[MessageParam], model: ModelSpec) -> AsyncIterator[StreamEvent]` is the harness's entry point. `model` and `max_tokens` come from the `ModelSpec`.
- The SDK methods inherited by `ModelClient` (such as `messages.create` and `messages.stream`) remain callable, but they bypass `retry`, the ledger and the dump hook.
- `messages` is copied into a list once, before the first attempt, so a one-shot iterator can be resent on retry.
- `StreamEvent` is `ParsedMessageStreamEvent[None] | Retrying | MessageComplete`.
- Every SDK stream event is passed to the caller for live rendering.
- `MessageComplete` is yielded last and carries the final `anthropic.types.Message` and the response's `request_id` (`str | None`, as the SDK reports it).
- Round-tripping holds: the content of an assistant `Message` can be sent back unchanged as the assistant turn of the next request, including thinking signatures and block types the harness does not handle itself.
- The `request-id` of each response is recorded on results and errors for diagnosis.
- An optional hook receives each request and the response events, for the request/response dump in section 15. It is off by default.

### 4. Retries and backoff (`retry`)
- Retryable failures, decided by `is_retryable`:
  - `anthropic.APIConnectionError`, which includes `APITimeoutError`
  - `anthropic.APIStatusError` with HTTP 408, 409, 429, 500, 502, 503, 504 or 529
  - `anthropic.APIStatusError` whose `type` is `overloaded_error` or `api_error`. This is how the SDK raises an `error` event that arrives inside the stream: the status code is the stream's 200 and the error kind is in `type`.
- All other API errors are re-raised unchanged.
- `retry_delay` takes the delay from the `retry-after` header, in seconds, when present. Otherwise it is exponential backoff with full jitter: a random delay between 0 and `min(MAX_DELAY, BASE_DELAY * 2 ** (attempt - 1))`.
- `BASE_DELAY` is 0.5 seconds and `MAX_DELAY` is 8 seconds, both module constants matching the SDK's own defaults.
- The maximum retry count comes from `ClientConfig.max_retries`. When it is used up, `RetriesExhausted` is raised, chained from the last error.
- Content has started once a `content_block_start` event has been passed to the caller. A failure after that is not retried. It is raised as `StreamInterrupted` carrying the partial message, chained from the SDK error, and the caller decides what to do.
- A failure before content has started is retried in full, so a `message_start` event already passed to the caller is sent again by the next attempt.
- Each retry yields a `Retrying` event, a keyword-only dataclass with `attempt`, `delay` and `reason` (the SDK `APIError`), so the UI can show it.

### 5. Stop-reason handling (`stop`)
- Every `stop_reason` maps to an explicit outcome that the agent loop must handle; there is no implicit fallthrough.

  | `stop_reason` | Outcome |
  | --- | --- |
  | `end_turn` | turn finished |
  | `tool_use` | run the tools and continue |
  | `stop_sequence` | turn finished; the matched sequence is exposed |
  | `max_tokens` | truncated; the caller chooses to continue or surface it |
  | `pause_turn` | resend the conversation with this assistant turn appended |
  | `refusal` | surface to the user, no retry |
  | `model_context_window_exceeded` | context full; hand off to compaction |
  | unknown value | surfaced as `unknown`, carrying the raw string |
- Helpers for the two resend cases, both returning a new request rather than mutating the old one:
  - `pause_turn`: append the assistant content unchanged.
  - `max_tokens` continuation: append the partial assistant turn. This helper is refused when the last block is an incomplete `tool_use`, which cannot be continued.

### 6. Usage and cost (`usage`)
- Token counts come from the SDK's `Usage` on each `Message`.
- `UsageTotals` holds the counts taken from a `Usage`:
  - `input_tokens`
  - `output_tokens`
  - `cache_write_5m_tokens` and `cache_write_1h_tokens`, from the API's `cache_creation` split. When the split is not reported, all of `cache_creation_input_tokens` counts as 5-minute writes.
  - `cache_read_tokens`
  - `web_search_requests` and `web_fetch_requests`, the server tool use counts
- `UsageTotals` instances add together with `+`.
- `UsageLedger` stores each turn's `Usage` in `turns: dict[str, list[Usage]]`, keyed by model ID. `record(model, usage)` appends a turn, and `totals` gives the session totals. Each `Usage` in the lists is a per-turn value.
- The ledger includes failed and cancelled turns when the API returned usage before the failure.
- Cache hit rate (`UsageTotals.cache_hit_rate`) is cache-read tokens divided by all input tokens (uncached, cache-write and cache-read).
- Cost comes from a pricing table passed in by the caller, a `dict[str, ModelPricing]` keyed by model ID. `ModelPricing` holds per-million-token `Decimal` rates for input, output, 5-minute cache write, 1-hour cache write and cache read. No prices are hardcoded.
- `UsageLedger.cost` returns `None` ("unknown") when any model in the ledger is missing from the pricing table, never zero.
- Exact `Decimal` arithmetic for cost.

### 7. Cancellation
- Cancelling the task that iterates `stream_message`, through standard `asyncio` cancellation, closes the HTTP response promptly and raises `CancelledError` to the caller.
- The client stays usable after a cancel.
- Before the error propagates, the partial message and any usage seen so far are recorded on the ledger.
- A cancelled turn never yields a `MessageComplete`, so the caller cannot accidentally append a half-finished assistant turn to history.
- Signal handling (Ctrl-C) belongs to the UI layer. It maps the signal to task cancellation; model I/O installs no signal handlers.

### 8. Errors (`errors`)
- API, connection and timeout errors are the SDK's own exceptions (`anthropic.APIStatusError` and its subclasses, `anthropic.APIConnectionError`, `anthropic.APITimeoutError`), raised unwrapped. They carry the HTTP status, the API error body and the `request-id`.
- Model I/O defines only the errors the SDK has no equivalent for, under one base `ModelIOError`:
  - `ConfigError`
  - `StreamInterrupted`, with one field, `partial: Message`
  - `RetriesExhausted`, with one field, `attempts: int`
- Each error is a dataclass holding its data as fields, and its `__str__` builds the message from those fields. The dataclasses are not frozen, because `raise ... from` must be able to set `__cause__`.

## Out of scope for the minimal cut
- Non-streaming requests and the token-counting endpoint (section 4 can add them)
- Message Batches, Files API and model listing
- Other providers (Bedrock, Vertex) and other auth schemes
- Prompt assembly order and `cache_control` placement policy (section 5); this package only sends what it is given
