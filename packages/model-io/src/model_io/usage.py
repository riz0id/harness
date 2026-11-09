import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field, fields
from datetime import timedelta
from decimal import Decimal
from itertools import chain
from typing import Any, Self

from anthropic.types import CacheCreation, ServerToolUsage, Usage

__all__: list[str] = ["ModelPricing", "UsageLedger", "UsageTotals"]

CACHE_WRITE_FIELD: re.Pattern[str] = re.compile(r"ephemeral_(\d+)([smhd])_input_tokens")
TTL_UNITS: dict[str, str] = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days"}


@dataclass(kw_only=True)
class ModelPricing:
    input: Decimal
    output: Decimal
    cache_read: Decimal
    cache_write: dict[timedelta, Decimal]


@dataclass(kw_only=True)
class UsageTotals:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: Counter[timedelta] = field(default_factory=Counter)
    cache_write_unattributed_tokens: int = 0
    web_search_requests: int = 0
    web_fetch_requests: int = 0

    @classmethod
    def from_usage(cls, usage: Usage) -> Self:
        cache_creation: CacheCreation | None = usage.cache_creation
        breakdown: dict[str, Any] = (
            cache_creation.model_dump() if cache_creation is not None else {}
        )
        cache_write: Counter[timedelta] = Counter()

        for name, value in breakdown.items():
            found: re.Match[str] | None = CACHE_WRITE_FIELD.fullmatch(name)

            if found is not None and isinstance(value, int) and value > 0:
                ttl: timedelta = timedelta(**{TTL_UNITS[found[2]]: int(found[1])})
                cache_write.update({ttl: value})

        server: ServerToolUsage = usage.server_tool_use or ServerToolUsage(
            web_search_requests=0, web_fetch_requests=0
        )

        return cls(
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=usage.cache_read_input_tokens or 0,
            cache_write_tokens=cache_write,
            cache_write_unattributed_tokens=(usage.cache_creation_input_tokens or 0)
            - cache_write.total(),
            web_search_requests=server.web_search_requests,
            web_fetch_requests=server.web_fetch_requests,
        )

    def __add__(self: Self, other: UsageTotals) -> UsageTotals:
        values: dict[str, Any] = {}

        for item in fields(self):
            values[item.name] = getattr(self, item.name) + getattr(other, item.name)

        return UsageTotals(**values)

    @property
    def cache_hit_rate(self: Self) -> float:
        total: int = (
            self.input_tokens
            + self.cache_write_tokens.total()
            + self.cache_write_unattributed_tokens
            + self.cache_read_tokens
        )

        return self.cache_read_tokens / total if total > 0 else 0.0

    def cost(self: Self, pricing: ModelPricing) -> Decimal | None:
        if self.cache_write_unattributed_tokens > 0:
            return None

        total: Decimal = (
            self.input_tokens * pricing.input
            + self.output_tokens * pricing.output
            + self.cache_read_tokens * pricing.cache_read
        )

        for ttl, tokens in self.cache_write_tokens.items():
            rate: Decimal | None = pricing.cache_write.get(ttl)

            if rate is None:
                return None

            total: Decimal = total + tokens * rate

        return total / Decimal(1_000_000)


def sum_usages(usages: Iterable[Usage]) -> UsageTotals:
    totals: UsageTotals = UsageTotals()

    for usage in usages:
        totals: UsageTotals = totals + UsageTotals.from_usage(usage)

    return totals


@dataclass
class UsageLedger:
    turns: dict[str, list[Usage]] = field(default_factory=dict)

    def record(self: Self, model: str, usage: Usage) -> None:
        self.turns.setdefault(model, []).append(usage)

    @property
    def totals(self: Self) -> UsageTotals:
        return sum_usages(chain.from_iterable(self.turns.values()))

    def cost(self: Self, pricing: dict[str, ModelPricing]) -> Decimal | None:
        total: Decimal = Decimal(0)

        for model, usages in self.turns.items():
            model_pricing: ModelPricing | None = pricing.get(model)

            if model_pricing is None:
                return None

            model_cost: Decimal | None = sum_usages(usages).cost(model_pricing)

            if model_cost is None:
                return None

            total: Decimal = total + model_cost

        return total
