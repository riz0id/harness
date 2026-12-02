import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from anthropic import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT
from hypothesis import given
from hypothesis import strategies as st
from model_io.config import ClientConfig
from model_io.errors import ConfigError

PARTS: list[str] = ["connect", "read", "write", "pool"]
NUMERIC: list[str] = [
    "retry.retry_limit",
    "retry.base_delay",
    "retry.max_delay",
    *(f"timeout.{part}" for part in PARTS),
]
VALUES: st.SearchStrategy[str] = st.text("abc", min_size=1, max_size=3)
LAYERS: st.SearchStrategy[dict[str, str]] = st.fixed_dictionaries(
    {}, optional={"api_key": VALUES, "base_url": VALUES}
)
ENVIRONMENTS: st.SearchStrategy[dict[str, str]] = st.fixed_dictionaries(
    {},
    optional={
        "ANTHROPIC_API_KEY": st.just("") | VALUES,
        "ANTHROPIC_BASE_URL": st.just("") | VALUES,
    },
)
INVALID: st.SearchStrategy[tuple[str, str]] = st.one_of(
    st.tuples(
        st.sampled_from(NUMERIC),
        st.integers(-1000, -1).map(str) | st.sampled_from(["true", '"a"']),
    ),
    st.tuples(
        st.sampled_from(["", "retry.", "timeout."]),
        st.text("xyz", min_size=1, max_size=3),
    ).map(lambda parts: (parts[0] + parts[1], "1")),
)


@given(LAYERS, ENVIRONMENTS, LAYERS)
def test_resolve_prefers_argument_then_environment_then_file(
    arguments: dict[str, str], environment: dict[str, str], file: dict[str, str]
) -> None:
    key: str | None = (
        arguments.get("api_key")
        or environment.get("ANTHROPIC_API_KEY")
        or file.get("api_key")
    )
    fallback: str = (
        ClientConfig.base_url
        if environment.get("ANTHROPIC_BASE_URL") == ""
        else file.get("base_url", ClientConfig.base_url)
    )
    base_url: str = (
        arguments.get("base_url") or environment.get("ANTHROPIC_BASE_URL") or fallback
    )

    with (
        tempfile.TemporaryDirectory() as directory,
        patch.dict(os.environ, environment, clear=True),
    ):
        path: Path = Path(directory) / "config.toml"
        path.write_text(
            "".join(f"{name} = {json.dumps(value)}\n" for name, value in file.items()),
            encoding="utf-8",
        )

        if key is None:
            with pytest.raises(ConfigError):
                ClientConfig.resolve(
                    path,
                    api_key=arguments.get("api_key"),
                    base_url=arguments.get("base_url"),
                )
        else:
            config: ClientConfig = ClientConfig.resolve(
                path,
                api_key=arguments.get("api_key"),
                base_url=arguments.get("base_url"),
            )

            assert config.api_key == key
            assert config.base_url == base_url
            assert config.retry_policy.retry_limit == DEFAULT_MAX_RETRIES


@given(
    st.integers(0, 10),
    st.integers(0, 60),
    st.integers(0, 60),
    st.lists(st.integers(400, 599)),
    st.fixed_dictionaries({}, optional={part: st.integers(0, 600) for part in PARTS}),
)
def test_file_settings_are_read_back(
    retry_limit: int,
    base_delay: int,
    max_delay: int,
    codes: list[int],
    timeout: dict[str, int],
) -> None:
    document: str = (
        "[retry]\n"
        f"retry_limit = {retry_limit}\n"
        f"base_delay = {base_delay}\n"
        f"max_delay = {max_delay}\n"
        f"retryable_status_codes = {codes}\n"
        "[timeout]\n"
    ) + "".join(f"{part} = {value}\n" for part, value in timeout.items())

    with tempfile.TemporaryDirectory() as directory:
        path: Path = Path(directory) / "config.toml"
        path.write_text(document, encoding="utf-8")
        config: ClientConfig = ClientConfig.resolve(path, api_key="key")

    assert config.retry_policy.retry_limit == retry_limit
    assert config.retry_policy.base_delay == base_delay
    assert config.retry_policy.max_delay == max_delay
    assert config.retry_policy.retryable_status_codes == frozenset(codes)

    for part in PARTS:
        assert getattr(config.timeout, part) == timeout.get(
            part, getattr(DEFAULT_TIMEOUT, part)
        )


@given(INVALID)
def test_invalid_settings_are_rejected(setting: tuple[str, str]) -> None:
    name, literal = setting

    with tempfile.TemporaryDirectory() as directory:
        path: Path = Path(directory) / "config.toml"
        path.write_text(f"{name} = {literal}\n", encoding="utf-8")

        with pytest.raises(ConfigError):
            ClientConfig.resolve(path, api_key="key")
