from datetime import UTC, datetime
from email.utils import format_datetime

import httpx2
from anthropic import APIConnectionError, APIError, APIStatusError
from hypothesis import given
from hypothesis import strategies as st
from model_io.retry import RetryPolicy

REQUEST: httpx2.Request = httpx2.Request(
    "POST", "https://api.anthropic.com/v1/messages"
)
STATUSES: st.SearchStrategy[int] = st.integers(400, 599)
KINDS: st.SearchStrategy[str | None] = st.none() | st.sampled_from(
    ["overloaded_error", "api_error", "invalid_request_error"]
)
POLICIES: st.SearchStrategy[RetryPolicy] = st.builds(
    RetryPolicy,
    retry_limit=st.integers(0, 5),
    base_delay=st.floats(0, 10),
    max_delay=st.floats(0, 10),
)
DATES: st.SearchStrategy[str] = st.datetimes(
    min_value=datetime(2000, 1, 1),
    max_value=datetime(2100, 1, 1),
    timezones=st.just(UTC),
).map(lambda moment: format_datetime(moment, usegmt=True))
RETRY_AFTERS: st.SearchStrategy[str | None] = st.one_of(
    st.none(),
    st.integers(0, 100).map(str),
    DATES,
    st.text(st.characters(min_codepoint=32, max_codepoint=126), max_size=10),
)


def status_error(
    status: int, kind: str | None, retry_after: str | None
) -> APIStatusError:
    headers: dict[str, str] = (
        {} if retry_after is None else {"retry-after": retry_after}
    )
    body: dict[str, object] | None = None if kind is None else {"error": {"type": kind}}

    return APIStatusError(
        "error",
        response=httpx2.Response(status, headers=headers, request=REQUEST),
        body=body,
    )


FAILURES: st.SearchStrategy[APIError] = st.one_of(
    st.builds(APIConnectionError, message=st.text(), request=st.just(REQUEST)),
    st.builds(status_error, STATUSES, KINDS, RETRY_AFTERS),
)


@given(POLICIES, FAILURES, st.integers(1, 10))
def test_delay_stays_within_max_delay(
    policy: RetryPolicy, error: APIError, attempt: int
) -> None:
    assert 0 <= policy.delay(error, attempt) <= policy.max_delay


@given(POLICIES, STATUSES, st.integers(0, 100), st.integers(1, 10))
def test_delay_honours_a_retry_after_in_seconds(
    policy: RetryPolicy, status: int, seconds: int, attempt: int
) -> None:
    error: APIStatusError = status_error(status, None, str(seconds))

    assert policy.delay(error, attempt) == min(policy.max_delay, seconds)


@given(POLICIES, STATUSES, KINDS)
def test_status_errors_retry_by_code_or_type(
    policy: RetryPolicy, status: int, kind: str | None
) -> None:
    expected: bool = (
        status in policy.retryable_status_codes or kind in policy.retryable_error_types
    )

    assert policy.is_retryable(status_error(status, kind, None)) == expected
