from datetime import timedelta
from decimal import Decimal

from anthropic.types import CacheCreation, ServerToolUsage, Usage
from hypothesis import given
from hypothesis import strategies as st
from model_io.usage import ModelPricing, UsageLedger, UsageTotals, sum_usages

MODELS: list[str] = ["a", "b"]
TOKENS: st.SearchStrategy[int] = st.integers(0, 1000)
PRICES: st.SearchStrategy[Decimal] = st.decimals(0, 100, places=2)
PRICINGS: st.SearchStrategy[ModelPricing] = st.builds(
    ModelPricing,
    input=PRICES,
    output=PRICES,
    cache_read=PRICES,
    cache_write=st.fixed_dictionaries(
        {timedelta(minutes=5): PRICES, timedelta(hours=1): PRICES}
    ),
)


@st.composite
def usages(draw: st.DrawFn, unattributed: st.SearchStrategy[int] = TOKENS) -> Usage:
    creation: CacheCreation | None = draw(
        st.none()
        | st.builds(
            CacheCreation,
            ephemeral_1h_input_tokens=TOKENS,
            ephemeral_5m_input_tokens=TOKENS,
        )
    )
    attributed: int = (
        0
        if creation is None
        else creation.ephemeral_1h_input_tokens + creation.ephemeral_5m_input_tokens
    )

    return Usage(
        input_tokens=draw(TOKENS),
        output_tokens=draw(TOKENS),
        cache_read_input_tokens=draw(st.none() | TOKENS),
        cache_creation=creation,
        cache_creation_input_tokens=attributed + draw(unattributed),
        server_tool_use=draw(
            st.none()
            | st.builds(
                ServerToolUsage,
                web_search_requests=TOKENS,
                web_fetch_requests=TOKENS,
            )
        ),
    )


TURNS: st.SearchStrategy[list[tuple[str, Usage]]] = st.lists(
    st.tuples(st.sampled_from(MODELS), usages())
)
PRICED_TURNS: st.SearchStrategy[list[tuple[str, Usage]]] = st.lists(
    st.tuples(st.sampled_from(MODELS), usages(st.just(0)))
)


@given(usages(), PRICINGS)
def test_totals_account_for_every_token(usage: Usage, pricing: ModelPricing) -> None:
    totals: UsageTotals = UsageTotals.from_usage(usage)
    written: int = (
        totals.cache_write_tokens.total() + totals.cache_write_unattributed_tokens
    )

    assert totals.input_tokens == usage.input_tokens
    assert totals.output_tokens == usage.output_tokens
    assert totals.cache_read_tokens == (usage.cache_read_input_tokens or 0)
    assert written == (usage.cache_creation_input_tokens or 0)
    assert 0.0 <= totals.cache_hit_rate <= 1.0
    assert (totals.cost(pricing) is None) == (
        totals.cache_write_unattributed_tokens > 0
    )


@given(TURNS, TURNS)
def test_ledger_totals_are_additive(
    first: list[tuple[str, Usage]], second: list[tuple[str, Usage]]
) -> None:
    ledger: UsageLedger = UsageLedger()

    for model, usage in [*first, *second]:
        ledger.record(model, usage)

    assert ledger.totals == sum_usages(usage for model, usage in first) + sum_usages(
        usage for model, usage in second
    )


@given(PRICED_TURNS, st.fixed_dictionaries({model: PRICINGS for model in MODELS}))
def test_ledger_cost_is_the_sum_of_turn_costs(
    turns: list[tuple[str, Usage]], pricing: dict[str, ModelPricing]
) -> None:
    ledger: UsageLedger = UsageLedger()
    expected: Decimal = Decimal(0)

    for model, usage in turns:
        cost: Decimal | None = UsageTotals.from_usage(usage).cost(pricing[model])

        assert cost is not None

        ledger.record(model, usage)
        expected: Decimal = expected + cost

    assert ledger.cost(pricing) == expected
