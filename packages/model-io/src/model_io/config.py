import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Self

from anthropic import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT, Timeout

from model_io.errors import ConfigError
from model_io.retry import RetryPolicy

__all__: list[str] = ["ClientConfig"]


def first[T](*values: T | None, default: T) -> T:
    for value in values:
        if value is not None:
            return value

    return default


def expect[T](value: Any, kind: type[T], setting: str) -> T:
    if isinstance(value, kind) and (kind is bool or not isinstance(value, bool)):
        return value
    else:
        raise ConfigError(setting, kind.__name__, type(value).__name__)


def expect_positive_number(value: Any, setting: str) -> float:
    match value:
        case bool():
            raise ConfigError(setting, "float", "bool")
        case int() | float() if value < 0:
            raise ConfigError(setting, "non-negative", str(value))
        case int() | float():
            return float(value)
        case _:
            raise ConfigError(setting, "float", type(value).__name__)


def expect_list[T](value: Any, kind: type[T], setting: str) -> list[T]:
    items: list[T] = []

    for item in expect(value, list, setting):
        items.append(expect(item, kind, setting))

    return items


def read_timeout(table: Any) -> Timeout:
    settings: dict[str, Any] = {} if table is None else expect(table, dict, "timeout")
    parts: dict[str, float | None] = {
        "connect": DEFAULT_TIMEOUT.connect,
        "read": DEFAULT_TIMEOUT.read,
        "write": DEFAULT_TIMEOUT.write,
        "pool": DEFAULT_TIMEOUT.pool,
    }

    for name, value in settings.items():
        match name:
            case "connect" | "read" | "write" | "pool":
                parts[name] = expect_positive_number(value, f"timeout.{name}")
            case _:
                raise ConfigError(f"timeout.{name}", "a known setting", "unknown")

    return Timeout(**parts)


def read_retry_policy(table: Any) -> RetryPolicy:
    settings: dict[str, Any] = {} if table is None else expect(table, dict, "retry")
    options: dict[str, Any] = {"retry_limit": DEFAULT_MAX_RETRIES}

    for name, value in settings.items():
        match name:
            case "retry_limit":
                retry_limit: int = expect(value, int, f"retry.{name}")

                if retry_limit < 0:
                    raise ConfigError(f"retry.{name}", "non-negative", str(retry_limit))

                options[name] = retry_limit
            case "base_delay" | "max_delay":
                options[name] = expect_positive_number(value, f"retry.{name}")
            case "retryable_status_codes":
                options[name] = frozenset(expect_list(value, int, f"retry.{name}"))
            case "retryable_error_types":
                options[name] = frozenset(expect_list(value, str, f"retry.{name}"))
            case _:
                raise ConfigError(f"retry.{name}", "a known setting", "unknown")

    return RetryPolicy(**options)


def check_settings(file: dict[str, Any]) -> None:
    for name in file:
        match name:
            case "api_key" | "base_url" | "betas" | "timeout" | "retry":
                pass
            case _:
                raise ConfigError(name, "a known setting", "unknown")


@dataclass(kw_only=True)
class ClientConfig:
    api_key: str = field(repr=False)
    base_url: str = "https://api.anthropic.com"
    betas: list[str] = field(default_factory=list)
    timeout: Timeout
    retry_policy: RetryPolicy

    @classmethod
    def resolve(
        cls,
        path: Path | None = None,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        betas: list[str] | None = None,
        timeout: Timeout | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> Self:
        file: dict[str, Any] = (
            tomllib.loads(path.read_text(encoding="utf-8"))
            if isinstance(path, Path)
            else {}
        )

        check_settings(file)

        file_key: str | None = (
            expect(file["api_key"], str, "api_key") if "api_key" in file else None
        )
        key: str | None = first(
            api_key,
            os.environ.get("ANTHROPIC_API_KEY") or None,
            file_key,
            default=None,
        )

        if key is None:
            raise ConfigError(
                "api_key",
                "set by argument, ANTHROPIC_API_KEY, or the config file",
                "nothing",
            )

        env_base_url: str | None = os.environ.get("ANTHROPIC_BASE_URL")

        if env_base_url == "":
            env_base_url: str | None = cls.base_url

        return cls(
            api_key=key,
            base_url=expect(
                value=first(
                    base_url,
                    env_base_url,
                    file.get("base_url"),
                    default=cls.base_url,
                ),
                kind=str,
                setting="base_url",
            ),
            betas=expect_list(
                value=first(betas, file.get("betas"), default=[]),
                kind=str,
                setting="betas",
            ),
            timeout=(
                timeout if timeout is not None else read_timeout(file.get("timeout"))
            ),
            retry_policy=(
                retry_policy
                if retry_policy is not None
                else read_retry_policy(file.get("retry"))
            ),
        )
