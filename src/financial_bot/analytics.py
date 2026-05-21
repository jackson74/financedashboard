"""Financial analysis helpers."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

from financial_bot.models import CategorySpend, FinancialSnapshot, Transaction


MONEY_QUANT = Decimal("0.01")
PERCENT_QUANT = Decimal("0.1")


def money(value: Decimal) -> str:
    """Format a Decimal as USD."""

    quantized = value.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)
    sign = "-" if quantized < Decimal("0") else ""
    return f"{sign}${abs(quantized):,.2f}"


def percent(value: Decimal) -> str:
    """Format a Decimal ratio as a percentage."""

    return f"{(value * Decimal('100')).quantize(PERCENT_QUANT)}%"


def build_snapshot(transactions: list[Transaction]) -> FinancialSnapshot:
    """Compute the bot's main financial snapshot."""

    income = sum(
        (transaction.amount for transaction in transactions if transaction.is_income),
        Decimal("0"),
    )
    expenses = sum(
        (
            transaction.absolute_amount
            for transaction in transactions
            if transaction.is_expense
        ),
        Decimal("0"),
    )
    net_cash_flow = income - expenses
    savings_rate = net_cash_flow / income if income > Decimal("0") else None

    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    category_counts: dict[str, int] = defaultdict(int)
    expenses_only = [transaction for transaction in transactions if transaction.is_expense]
    for transaction in expenses_only:
        category_totals[transaction.category] += transaction.absolute_amount
        category_counts[transaction.category] += 1

    spending_by_category = tuple(
        CategorySpend(category, amount, category_counts[category])
        for category, amount in sorted(
            category_totals.items(), key=lambda item: item[1], reverse=True
        )
    )
    largest_expenses = tuple(
        sorted(expenses_only, key=lambda transaction: transaction.absolute_amount, reverse=True)[
            :5
        ]
    )

    return FinancialSnapshot(
        income=income,
        expenses=expenses,
        net_cash_flow=net_cash_flow,
        savings_rate=savings_rate,
        spending_by_category=spending_by_category,
        largest_expenses=largest_expenses,
        unusual_expenses=_find_unusual_expenses(expenses_only),
        transaction_count=len(transactions),
    )


def _find_unusual_expenses(expenses: list[Transaction]) -> tuple[Transaction, ...]:
    if len(expenses) < 4:
        return tuple(
            sorted(expenses, key=lambda transaction: transaction.absolute_amount, reverse=True)[
                :2
            ]
        )

    amounts = [transaction.absolute_amount for transaction in expenses]
    median_amount = Decimal(str(median(amounts)))
    threshold = max(median_amount * Decimal("2.5"), Decimal("100"))
    unusual = [
        transaction
        for transaction in expenses
        if transaction.absolute_amount >= threshold
    ]
    return tuple(
        sorted(unusual, key=lambda transaction: transaction.absolute_amount, reverse=True)[
            :5
        ]
    )
