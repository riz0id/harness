import random
from dataclasses import dataclass
from typing import Self

from anthropic import APIConnectionError, APIError, APIStatusError

__all__: list[str] = ["RetryPolicy", "Retrying"]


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
                return min(
                    self.max_delay, float(error.response.headers["retry-after"])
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
