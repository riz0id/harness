from dataclasses import dataclass

__all__: list[str] = ["ModelSpec"]


@dataclass(frozen=True, kw_only=True)
class ModelSpec:
    model: str
    max_tokens: int
    context_window: int = 200_000
