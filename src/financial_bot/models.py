"""Core data models for the financial bot."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Transaction:
    """A normalized financial transaction.

    Positive amounts are income and negative amounts are spending.
    """

    posted_at: date
    description: str
    amount: Decimal
    category: str = "Uncategorized"
    account: str | None = None

    @property
    def is_income(self) -> bool:
        return self.amount > Decimal("0")

    @property
    def is_expense(self) -> bool:
        return self.amount < Decimal("0")

    @property
    def absolute_amount(self) -> Decimal:
        return abs(self.amount)


@dataclass(frozen=True, slots=True)
class CategorySpend:
    category: str
    amount: Decimal
    transaction_count: int


@dataclass(frozen=True, slots=True)
class FinancialSnapshot:
    income: Decimal
    expenses: Decimal
    net_cash_flow: Decimal
    savings_rate: Decimal | None
    spending_by_category: tuple[CategorySpend, ...]
    largest_expenses: tuple[Transaction, ...]
    unusual_expenses: tuple[Transaction, ...]
    transaction_count: int


@dataclass(frozen=True, slots=True)
class BotResponse:
    answer: str
    intent: str
    highlights: tuple[str, ...] = field(default_factory=tuple)
    next_steps: tuple[str, ...] = field(default_factory=tuple)
    disclaimer: str = (
        "Educational summary only; not investment, tax, legal, or accounting advice."
    )
