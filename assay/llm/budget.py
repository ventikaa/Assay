"""Spending and call limits for model usage.

The budget is checked BEFORE each call and updated AFTER it, so a run can
overshoot the limit by at most one call. Cache hits never touch the budget.
Set a hard cap in your provider's dashboard as well: this is a second guard.
"""

from __future__ import annotations

from dataclasses import dataclass


class BudgetExceededError(RuntimeError):
    """Raised instead of making a call that would go past the limit."""


@dataclass(frozen=True)
class Pricing:
    """Dollars per million tokens. You supply these; Assay does not guess prices."""

    input_per_mtok: float
    output_per_mtok: float

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens * self.input_per_mtok + output_tokens * self.output_per_mtok
        ) / 1_000_000


class Budget:
    """Tracks calls and estimated spend.

    `pricing` is the default rate. When several models with different prices are
    in use, pass the most expensive rate here as a safe upper bound and give the
    client a per-model price table; the per-model rate is used when available.
    """

    def __init__(
        self,
        max_cost_usd: float | None = None,
        max_calls: int | None = None,
        pricing: Pricing | None = None,
    ) -> None:
        if max_cost_usd is not None and pricing is None:
            raise ValueError("a cost cap needs pricing so cost can be estimated")
        if max_cost_usd is None and max_calls is None:
            raise ValueError("set at least one limit: max_cost_usd or max_calls")
        self.max_cost_usd = max_cost_usd
        self.max_calls = max_calls
        self.pricing = pricing
        self.spent_usd = 0.0
        self.calls = 0

    def check(self) -> None:
        if self.max_calls is not None and self.calls >= self.max_calls:
            raise BudgetExceededError(f"call limit reached ({self.calls}/{self.max_calls})")
        if self.max_cost_usd is not None and self.spent_usd >= self.max_cost_usd:
            raise BudgetExceededError(
                f"cost limit reached (${self.spent_usd:.4f}/${self.max_cost_usd:.4f})"
            )

    def record(self, input_tokens: int, output_tokens: int, pricing: Pricing | None = None) -> None:
        self.calls += 1
        rate = pricing or self.pricing
        if rate is not None:
            self.spent_usd += rate.cost(input_tokens, output_tokens)
