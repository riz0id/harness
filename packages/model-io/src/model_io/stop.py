from collections.abc import Iterable

from anthropic.types import Message, MessageParam

__all__: list[str] = ["resume_paused"]


def resume_paused(
    request: Iterable[MessageParam], message: Message
) -> list[MessageParam]:
    return [*request, {"role": "assistant", "content": message.content}]
