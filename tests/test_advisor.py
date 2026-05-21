from __future__ import annotations

import unittest
from datetime import date
from decimal import Decimal

from financial_bot.advisor import FinancialBot
from financial_bot.analytics import build_snapshot
from financial_bot.models import Transaction


def make_transaction(
    description: str,
    amount: str,
    category: str,
    day: int,
) -> Transaction:
    return Transaction(
        posted_at=date(2026, 5, day),
        description=description,
        amount=Decimal(amount),
        category=category,
        account="Checking",
    )


class FinancialBotTest(unittest.TestCase):
    def setUp(self) -> None:
        self.transactions = [
            make_transaction("Salary", "4200.00", "Income", 1),
            make_transaction("Bonus", "500.00", "Income", 2),
            make_transaction("Rent", "-1500.00", "Housing", 3),
            make_transaction("Grocery Store", "-118.42", "Food", 4),
            make_transaction("Coffee Shop", "-6.25", "Food", 5),
            make_transaction("Gas Station", "-48.10", "Transportation", 6),
            make_transaction("Internet Provider", "-79.99", "Utilities", 7),
            make_transaction("Unexpected Car Repair", "-640.00", "Transportation", 8),
        ]
        self.bot = FinancialBot()

    def test_snapshot_computes_summary_categories_and_unusual_expenses(self) -> None:
        snapshot = build_snapshot(self.transactions)

        self.assertEqual(Decimal("4700.00"), snapshot.income)
        self.assertEqual(Decimal("2392.76"), snapshot.expenses)
        self.assertEqual(Decimal("2307.24"), snapshot.net_cash_flow)
        self.assertEqual(Decimal("2307.24") / Decimal("4700.00"), snapshot.savings_rate)
        self.assertEqual("Housing", snapshot.spending_by_category[0].category)
        self.assertEqual(Decimal("1500.00"), snapshot.largest_expenses[0].absolute_amount)
        self.assertIn(
            "Unexpected Car Repair",
            [transaction.description for transaction in snapshot.unusual_expenses],
        )

    def test_summary_answer_contains_cash_flow_and_disclaimer(self) -> None:
        response = self.bot.answer("summarize my cash flow", self.transactions)

        self.assertEqual("summary", response.intent)
        self.assertIn("Income was $4,700.00", response.answer)
        self.assertIn("net cash flow was $2,307.24", response.answer)
        self.assertIn("Educational summary only", response.disclaimer)

    def test_category_spending_answer_lists_top_categories(self) -> None:
        response = self.bot.answer("where is my spending by category?", self.transactions)

        self.assertEqual("categories", response.intent)
        self.assertIn("Housing: $1,500.00", response.answer)
        self.assertIn("Transportation: $688.10", response.answer)

    def test_budget_answer_suggests_targets(self) -> None:
        response = self.bot.answer("help me make a budget", self.transactions)

        self.assertEqual("budget", response.intent)
        self.assertIn("starter target", response.answer)
        self.assertIn("Housing: current $1,500.00", response.answer)

    def test_unusual_answer_identifies_large_expenses(self) -> None:
        response = self.bot.answer("what unusual expenses stand out?", self.transactions)

        self.assertEqual("unusual", response.intent)
        self.assertIn("Unexpected Car Repair", response.answer)
        self.assertIn("$640.00", response.answer)

    def test_savings_rate_answer(self) -> None:
        response = self.bot.answer("what is my savings rate?", self.transactions)

        self.assertEqual("savings", response.intent)
        self.assertIn("49.1%", response.answer)


if __name__ == "__main__":
    unittest.main()
