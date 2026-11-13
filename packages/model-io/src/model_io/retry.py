import random
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Self

from anthropic import APIConnectionError, APIError, APIStatusError
from httpdate import httpdate_to_unixtime

__all__: list[str] = ["RetryPolicy", "Retrying"]


def parse_retry_after(s: str) -> int | datetime:
    if s.isascii() and s.isdigit():
        return int(s)
    else:
        return datetime.fromtimestamp(httpdate_to_unixtime(s), UTC)


@dataclass(kw_only=True)
class RetryPolicy:
    retry_limit: int
    base_delay: float = 0.5
    max_delay: float = 8.0
    retryable_status_codes: frozenset[int] = frozenset(
        {408, 409, 429, 500, 502, 503, 504, 529}
    )
    retryable_error_types: frozenset[str] = frozenset({"overloaded_error", "api_error"})

    def is_retryable(self: Self, error: APIError) -> bool:
        match error:
            case APIConnectionError():
                return True
            case APIStatusError() if (
                error.status_code in self.retryable_status_codes
                or error.type in self.retryable_error_types
            ):
                return True
            case _:
                return False

    def delay(self: Self, error: APIError, attempt: int) -> float:
        match error:
            case APIStatusError() if "retry-after" in error.response.headers:
                retry_after: int | datetime = parse_retry_after(
                    error.response.headers["retry-after"]
                )

                match retry_after:
                    case int():
                        return min(self.max_delay, retry_after)
                    case datetime():
                        return min(
                            self.max_delay,
                            (retry_after - datetime.now(UTC)).total_seconds(),
                        )
            case _:
                return random.uniform(
                    0, min(self.max_delay, self.base_delay * 2 ** (attempt - 1))
                )


@dataclass(kw_only=True)
class Retrying:
    attempt: int
    delay: float
    reason: APIError
