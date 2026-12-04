import asyncio
from collections.abc import AsyncIterator, Iterable
from dataclasses import dataclass
from typing import Self

import httpx2
from anthropic import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AsyncAnthropic,
)
from anthropic.lib.streaming import AsyncMessageStream, ParsedMessageStreamEvent
from anthropic.types import Message, MessageParam, ToolUnionParam

from model_io.config import ClientConfig
from model_io.errors import RetriesExhausted, StreamInterrupted
from model_io.model import ModelSpec
from model_io.retry import Retrying, RetryPolicy
from model_io.usage import UsageLedger

__all__: list[str] = ["MessageComplete", "ModelClient", "StreamEvent"]


@dataclass(kw_only=True)
class MessageComplete:
    message: Message
    request_id: str | None


type StreamEvent = ParsedMessageStreamEvent | Retrying | MessageComplete


class ModelClient(AsyncAnthropic):
    def __init__(
        self: Self,
        config: ClientConfig,
        http_client: httpx2.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=config.timeout,
            max_retries=0,
            default_headers={"anthropic-beta": ",".join(config.betas)}
            if config.betas
            else {},
            http_client=http_client,
        )
        self.retry_policy: RetryPolicy = config.retry_policy
        self.ledger: UsageLedger = UsageLedger()

    async def stream_message(
        self: Self,
        messages: Iterable[MessageParam],
        model: ModelSpec,
        tools: Iterable[ToolUnionParam],
        system: str,
    ) -> AsyncIterator[StreamEvent]:
        request: list[MessageParam] = list(messages)
        definitions: list[ToolUnionParam] = list(tools)
        attempt: int = 0
        stream: AsyncMessageStream[None]

        while True:
            try:
                async with self.messages.stream(
                    model=model.model,
                    max_tokens=model.max_tokens,
                    messages=request,
                    tools=definitions,
                    system=system,
                ) as stream:
                    started: bool = False
                    received: bool = False

                    try:
                        try:
                            async for event in stream:
                                match event.type:
                                    case "message_start":
                                        received: bool = True
                                    case "content_block_start":
                                        started: bool = True

                                yield event
                        except httpx2.TimeoutException as error:
                            raise APITimeoutError(
                                request=stream.response.request
                            ) from error
                        except httpx2.TransportError as error:
                            raise APIConnectionError(
                                request=stream.response.request
                            ) from error
                    except APIError as error:
                        if started:
                            raise StreamInterrupted(
                                stream.current_message_snapshot
                            ) from error

                        raise
                    finally:
                        if received:
                            snapshot: Message = stream.current_message_snapshot
                            self.ledger.record(snapshot.model, snapshot.usage)

                    # anthropic 2.6.0 raises APIError only while the stream is read;
                    # get_final_message() and the async with exit do not raise it, so
                    # no retry can follow yielded content from here.
                    message: Message = await stream.get_final_message()

                    yield MessageComplete(message=message, request_id=stream.request_id)

                    return
            except APIError as error:
                if (
                    self.retry_policy.retry_limit == 0
                    or not self.retry_policy.is_retryable(error)
                ):
                    raise

                if attempt >= self.retry_policy.retry_limit:
                    raise RetriesExhausted(attempt) from error

                attempt: int = attempt + 1
                delay: float = self.retry_policy.delay(error, attempt)

                yield Retrying(attempt=attempt, delay=delay, reason=error)

                await asyncio.sleep(delay)
