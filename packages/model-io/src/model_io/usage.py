from dataclasses import dataclass, field
from decimal import Decimal
from typing import Self

from anthropic.types import CacheCreation, ServerToolUsage, Usage

__all__: list[str] = ["ModelPricing", "UsageLedger", "UsageTotals"]


@dataclass(kw_only=True)
class ModelPricing:
    input: Decimal
    output: Decimal
    cache_write_5m: Decimal
    cache_write_1h: Decimal
    cache_read: Decimal


@dataclass(kw_only=True)
class UsageTotals:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_write_5m_tokens: int = 0
    cache_write_1h_tokens: int = 0
    cache_read_tokens: int = 0
    web_search_requests: int = 0
    web_fetch_requests: int = 0

    @classmethod
    def from_usage(cls, usage: Usage) -> UsageTotals:
        cache_creation: CacheCreation | None = usage.cache_creation
        cache_write_5m: int = (
            cache_creation.ephemeral_5m_input_tokens
            if cache_creation is not None
            else usage.cache_creation_input_tokens or 0
        )
        cache_write_1h: int = (
            cache_creation.ephemeral_1h_input_tokens
            if cache_creation is not None
            else 0
        )
        server: ServerToolUsage | None = usage.server_tool_use

        return cls(
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_write_5m_tokens=cache_write_5m,
            cache_write_1h_tokens=cache_write_1h,
            cache_read_tokens=usage.cache_read_input_tokens or 0,
            web_search_requests=server.web_search_requests if server is not None else 0,
            web_fetch_requests=server.web_fetch_requests if server is not None else 0,
        )

    def __add__(self: Self, other: UsageTotals) -> UsageTotals:
        return UsageTotals(
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            cache_write_5m_tokens=self.cache_write_5m_tokens
            + other.cache_write_5m_tokens,
            cache_write_1h_tokens=self.cache_write_1h_tokens
            + other.cache_write_1h_tokens,
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
            web_search_requests=self.web_search_requests + other.web_search_requests,
            web_fetch_requests=self.web_fetch_requests + other.web_fetch_requests,
        )

    @property
    def cache_hit_rate(self) -> float:
        return self.cache_read_tokens / (
            self.input_tokens
            + self.cache_write_5m_tokens
            + self.cache_write_1h_tokens
            + self.cache_read_tokens
        )

    def cost(self: Self, pricing: ModelPricing) -> Decimal:
        return (
            self.input_tokens * pricing.input
            + self.output_tokens * pricing.output
            + self.cache_write_5m_tokens * pricing.cache_write_5m
            + self.cache_write_1h_tokens * pricing.cache_write_1h
            + self.cache_read_tokens * pricing.cache_read
        ) / Decimal(1_000_000)


@dataclass
class UsageLedger:
    turns: dict[str, list[Usage]] = field(default_factory=dict)

    def record(self: Self, model: str, usage: Usage) -> None:
        self.turns.setdefault(model, []).append(usage)

    @property
    def totals(self) -> UsageTotals:
        totals: UsageTotals = UsageTotals()
        usages: list[Usage]
        usage: Usage

        for usages in self.turns.values():
            for usage in usages:
                totals: UsageTotals = totals + UsageTotals.from_usage(usage)

        return totals

    def cost(self: Self, pricing: dict[str, ModelPricing]) -> Decimal | None:
        total: Decimal = Decimal(0)
        model: str
        usages: list[Usage]
        usage: Usage

        for model, usages in self.turns.items():
            model_pricing: ModelPricing | None = pricing.get(model)

            if model_pricing is None:
                return None

            for usage in usages:
                total: Decimal = total + UsageTotals.from_usage(usage).cost(
                    model_pricing
                )

        return total
