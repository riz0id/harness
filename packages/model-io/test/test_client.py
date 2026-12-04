import asyncio
import json

import httpx2
import pytest
from anthropic import DEFAULT_TIMEOUT, APIStatusError
from anthropic.types import MessageParam, TextBlock
from hypothesis import given
from hypothesis import strategies as st
from model_io.client import MessageComplete, ModelClient, StreamEvent
from model_io.config import ClientConfig
from model_io.errors import RetriesExhausted
from model_io.model import ModelSpec
from model_io.retry import Retrying, RetryPolicy

MODEL: ModelSpec = ModelSpec(model="model", max_tokens=16)
MESSAGES: list[MessageParam] = [{"role": "user", "content": "hello"}]
CHUNKS: st.SearchStrategy[list[str]] = st.lists(
    st.text(max_size=8), min_size=1, max_size=5
)
RETRYABLE: st.SearchStrategy[int] = st.sampled_from([503, 529])
NON_RETRYABLE: st.SearchStrategy[int] = st.sampled_from([400, 401, 403, 404, 422])
RETRY_LIMITS: st.SearchStrategy[int] = st.integers(1, 4)


def stream_body(chunks: list[str]) -> bytes:
    events: list[tuple[str, object]] = [
        (
            "message_start",
            {
                "type": "message_start",
                "message": {
                    "id": "msg_1",
                    "type": "message",
                    "role": "assistant",
                    "model": "model",
                    "content": [],
                    "stop_reason": None,
                    "stop_sequence": None,
                    "usage": {"input_tokens": 1, "output_tokens": 0},
                },
            },
        ),
        (
            "content_block_start",
            {
                "type": "content_block_start",
                "index": 0,
                "content_block": {"type": "text", "text": ""},
            },
        ),
        *(
            (
                "content_block_delta",
                {
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {"type": "text_delta", "text": chunk},
                },
            )
            for chunk in chunks
        ),
        ("content_block_stop", {"type": "content_block_stop", "index": 0}),
        (
            "message_delta",
            {
                "type": "message_delta",
                "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                "usage": {"output_tokens": 1},
            },
        ),
        ("message_stop", {"type": "message_stop"}),
    ]

    return "".join(
        f"event: {name}\ndata: {json.dumps(data)}\n\n" for name, data in events
    ).encode("utf-8")


def failure(status: int) -> tuple[int, bytes]:
    body: dict[str, object] = {
        "type": "error",
        "error": {"type": "invalid_request_error", "message": "failure"},
    }

    return status, json.dumps(body).encode("utf-8")


def client_serving(
    replies: list[tuple[int, bytes]], retry_limit: int, seen: list[httpx2.Request]
) -> ModelClient:
    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        reply: tuple[int, bytes] = replies[len(seen) - 1]

        return httpx2.Response(reply[0], content=reply[1])

    return ModelClient(
        config=ClientConfig(
            api_key="key",
            timeout=DEFAULT_TIMEOUT,
            retry_policy=RetryPolicy(
                retry_limit=retry_limit, base_delay=0, max_delay=0
            ),
        ),
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)),
    )


async def collect(client: ModelClient, events: list[StreamEvent]) -> None:
    async for event in client.stream_message(MESSAGES, MODEL, [], "system"):
        events.append(event)


def kind(event: StreamEvent) -> str:
    match event:
        case MessageComplete():
            return "complete"
        case Retrying():
            return "retrying"
        case _:
            return event.type


def expected_kinds(chunks: list[str]) -> list[str]:
    return [
        "message_start",
        "content_block_start",
        *["content_block_delta", "text"] * len(chunks),
        "content_block_stop",
        "message_delta",
        "message_stop",
        "complete",
    ]


@given(CHUNKS)
def test_successful_stream_yields_every_event_then_one_complete(
    chunks: list[str],
) -> None:
    seen: list[httpx2.Request] = []
    client: ModelClient = client_serving([(200, stream_body(chunks))], 0, seen)
    events: list[StreamEvent] = []

    asyncio.run(collect(client, events))

    completes: list[MessageComplete] = [
        event for event in events if isinstance(event, MessageComplete)
    ]
    texts: list[str] = [
        block.text
        for complete in completes
        for block in complete.message.content
        if isinstance(block, TextBlock)
    ]

    assert [kind(event) for event in events] == expected_kinds(chunks)
    assert texts == ["".join(chunks)]
    assert len(seen) == 1


@given(RETRYABLE, RETRY_LIMITS, CHUNKS)
def test_retryable_failure_then_success_yields_retrying_then_complete(
    status: int, retry_limit: int, chunks: list[str]
) -> None:
    seen: list[httpx2.Request] = []
    client: ModelClient = client_serving(
        [failure(status), (200, stream_body(chunks))], retry_limit, seen
    )
    events: list[StreamEvent] = []

    asyncio.run(collect(client, events))

    assert [kind(event) for event in events] == ["retrying", *expected_kinds(chunks)]
    assert [event.attempt for event in events if isinstance(event, Retrying)] == [1]
    assert len(seen) == 2


@given(RETRYABLE, RETRY_LIMITS)
def test_retryable_failure_on_every_attempt_raises_retries_exhausted(
    status: int, retry_limit: int
) -> None:
    seen: list[httpx2.Request] = []
    client: ModelClient = client_serving(
        [failure(status)] * (retry_limit + 1), retry_limit, seen
    )
    events: list[StreamEvent] = []

    with pytest.raises(RetriesExhausted):
        asyncio.run(collect(client, events))

    assert len(seen) == retry_limit + 1
    assert [event.attempt for event in events if isinstance(event, Retrying)] == list(
        range(1, retry_limit + 1)
    )


@given(NON_RETRYABLE, st.integers(0, 4))
def test_non_retryable_failure_raises_without_retrying(
    status: int, retry_limit: int
) -> None:
    seen: list[httpx2.Request] = []
    client: ModelClient = client_serving([failure(status)], retry_limit, seen)
    events: list[StreamEvent] = []

    with pytest.raises(APIStatusError):
        asyncio.run(collect(client, events))

    assert len(seen) == 1
    assert events == []


@given(RETRYABLE)
def test_zero_retry_limit_never_retries(status: int) -> None:
    seen: list[httpx2.Request] = []
    client: ModelClient = client_serving([failure(status)], 0, seen)
    events: list[StreamEvent] = []

    with pytest.raises(APIStatusError):
        asyncio.run(collect(client, events))

    assert len(seen) == 1
    assert events == []
