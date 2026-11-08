# Model I/O Requirements

Components and requirements for a minimal implementation of section 1, "Model I/O", of `plans/llm-harness-requirements.md`.

## Scope

Model I/O covers one request/response exchange with the Messages API: building and sending the request, streaming and assembling the response, retrying when the failure is transient, reporting why the model stopped, and counting tokens and cost. It does not own the conversation history, tool execution or the decision of what to send next. Those belong to the agent loop (section 2), which calls into this package.

## Package layout

- One uv workspace package, `packages/model-io`, importable as `model_io`, following the `packages/sandbox` layout (`src/model_io`, `test/`, `uv_build` backend, `requires-python = ">=3.14"`).
- Async-first public API built on `asyncio`.
- `httpx` as the only runtime dependency. The package talks to the HTTP API directly instead of wrapping the `anthropic` SDK, so the wire format, retry behaviour and caching-relevant byte layout stay under the harness's control.
- Modules:
  - `config`: connection settings
  - `types`: request, response and usage data types
  - `sse`: Server-Sent Events parser
  - `stream`: turns stream events into a message
  - `client`: HTTP transport and the public `stream_message` entry point
  - `retry`: retry classification and backoff
  - `stop`: stop-reason classification
  - `usage`: token and cost accounting
  - `errors`: exception hierarchy

## Components

### 1. Configuration (`config`)
- An immutable `ClientConfig` holding:
  - API key
  - base URL (default `https://api.anthropic.com`)
  - `anthropic-version` header value (default `2023-06-01`)
  - optional `anthropic-beta` values
  - connect and read timeouts
  - maximum retry count
- Resolution order, highest first: explicit arguments, then environment variables (`ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`), then a config file.
- The config file location and format are passed in by the caller. Model I/O does not search the filesystem for settings; layered settings are section 15's job.
- Startup fails with a clear error when no API key resolves.
- The API key never appears in `repr`, logs or error messages.

### 2. Model selection
- The model ID is part of an immutable `ModelSpec`, together with `max_tokens` and an optional context-window size.
- The caller creates one `ModelSpec` at startup and passes it to every call. Nothing in the package changes it mid-session, which keeps the prompt cache valid.
- Sub-agents get a different model by being given a separate `ModelSpec`, not by mutating the existing one.

### 3. Data types (`types`)
- Request type fields: system blocks, messages, tools, `tool_choice`, `stop_sequences`, `temperature`, `thinking` settings, `metadata` and a raw-extras mapping for fields the package does not model yet.
- Content block types:
  - `text`
  - `tool_use`
  - `tool_result`
  - `thinking`
  - `redacted_thinking`
  - `image`
  - `document`
  - `server_tool_use`
  - an `unknown` block that keeps the original JSON object verbatim
- `cache_control` support on system blocks, tool definitions and message content blocks.
- Serialization is deterministic: the same request produces the same bytes every time, with stable key order, no default fields that were never set, and no floats re-rendered differently. Prompt caching depends on this.
- Round-tripping holds: an assistant message parsed from the API serializes back to equivalent JSON. Thinking signatures and unknown blocks come back unchanged, so the agent loop can append the turn unmodified.
- A `Message` result type with:
  - `id`
  - `model`
  - `role`
  - content blocks
  - `stop_reason`
  - `stop_sequence`
  - `usage`

### 4. SSE parser (`sse`)
- Incremental parsing of a byte stream into `(event, data)` pairs following the SSE spec:
  - `event:` and `data:` fields
  - multi-line `data`
  - comment lines
  - LF, CRLF and CR line endings
  - events split across chunk boundaries
- No knowledge of the Messages API; it yields raw events only.

### 5. Stream assembler (`stream`)
- Consumes these Messages API events in order:
  - `message_start`
  - `content_block_start`
  - `content_block_delta`
  - `content_block_stop`
  - `message_delta`
  - `message_stop`
  - `ping`
  - `error`
- Delta types:
  - `text_delta`: appended to text
  - `input_json_delta`: partial JSON accumulated as a string and parsed once at `content_block_stop`
  - `thinking_delta`
  - `signature_delta`
  - `citations_delta`
- Unknown event and delta types are ignored without failing, so new API features do not break the client.
- Blocks are kept by `index`, so blocks that interleave are assembled correctly.
- Every parsed event is passed to the caller as a typed stream event, for live rendering, and the assembled `Message` is returned at the end.
- A protocol error is raised when the stream ends without `message_stop`, when a tool input holds invalid JSON, or when a delta refers to a block that was never started.

### 6. HTTP client (`client`)
- A `ModelClient` that owns one `httpx.AsyncClient` with connection reuse, and closes it through an async context manager.
- `stream_message(request, model) -> AsyncIterator[StreamEvent]` ending in a `MessageComplete` event that carries the `Message`. This is the only public call needed for the minimal cut.
- Every request sends `POST /v1/messages` with `stream: true`, the headers `x-api-key`, `anthropic-version` and `content-type`, and any configured beta header.
- The `request-id` response header is recorded on results and errors for diagnosis.
- An optional hook receives the exact request bytes and the response events, for the request/response dump in section 15. It is off by default.

### 7. Retries and backoff (`retry`)
- Retryable failures:
  - HTTP 408, 409, 429, 500, 502, 503, 504 and 529
  - connection errors and timeouts
  - an `error` event of type `overloaded_error` or `api_error` that arrives before any content block has started
- Non-retryable failures, raised at once as typed errors:
  - 400 (`invalid_request_error`)
  - 401 (`authentication_error`)
  - 403 (`permission_error`)
  - 404 (`not_found_error`)
  - 413 (`request_too_large`)
- Delay comes from the `retry-after` header when present. Otherwise it is exponential backoff with full jitter, capped by a maximum delay.
- The maximum attempt count comes from `ClientConfig`.
- Once content has started streaming to the caller, a mid-stream failure is not retried transparently. It is raised as `StreamInterrupted` carrying the partial message, and the caller decides what to do.
- Each retry emits a `Retrying` stream event with the attempt number, delay and reason, so the UI can show it.

### 8. Stop-reason handling (`stop`)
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

### 9. Usage and cost (`usage`)
- A `Usage` value per response, with:
  - `input_tokens`
  - `output_tokens`
  - `cache_creation_input_tokens`, split into 5-minute and 1-hour writes when the API reports them
  - `cache_read_input_tokens`
  - server tool use counts
- Built from `message_start` and updated by the cumulative counts in `message_delta`.
- A `UsageLedger` that records one entry per turn and gives per-turn and session totals.
- The ledger includes failed and cancelled turns when the API returned usage before the failure.
- Cache hit rate is cache-read tokens divided by all input tokens (uncached, cache-write and cache-read).
- Cost comes from a pricing table passed in by the caller, with per-million-token rates for input, output, 5-minute cache write, 1-hour cache write and cache read, keyed by model ID. No prices are hardcoded.
- A model missing from the pricing table gives a cost of "unknown", never zero.
- Exact `Decimal` arithmetic for cost.

### 10. Cancellation
- Cancelling the task that iterates `stream_message`, through standard `asyncio` cancellation, closes the HTTP response promptly and raises `CancelledError` to the caller.
- The connection pool stays usable after a cancel.
- Before the error propagates, the partial message and any usage seen so far are recorded on the ledger.
- A cancelled turn never yields a `MessageComplete`, so the caller cannot accidentally append a half-finished assistant turn to history.
- Signal handling (Ctrl-C) belongs to the UI layer. It maps the signal to task cancellation; model I/O installs no signal handlers.

### 11. Errors (`errors`)
- One base `ModelIOError`, with subclasses:
  - `ConfigError`
  - `AuthenticationError`
  - `PermissionError_`
  - `NotFoundError`
  - `InvalidRequestError`
  - `RequestTooLargeError`
  - `RateLimitError`
  - `OverloadedError`
  - `APIServerError`
  - `ConnectionError_`
  - `StreamProtocolError`
  - `StreamInterrupted`
  - `RetriesExhausted`
- Every API error carries the HTTP status, the API error `type`, its message and the `request-id`.

## Out of scope for the minimal cut
- Non-streaming requests and the token-counting endpoint (section 4 can add them)
- Message Batches, Files API and model listing
- Other providers (Bedrock, Vertex) and other auth schemes
- Prompt assembly order and `cache_control` placement policy (section 5); this package only serializes what it is given
