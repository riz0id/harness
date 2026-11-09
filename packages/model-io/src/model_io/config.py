from dataclasses import dataclass, field

from anthropic import Timeout

__all__: list[str] = ["ClientConfig"]


@dataclass(kw_only=True)
class ClientConfig:
    api_key: str = field(repr=False)
    base_url: str = "https://api.anthropic.com"
    betas: list[str] = field(default_factory=list)
    timeout: Timeout
    max_retries: int
