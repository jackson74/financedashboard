"""Conversational financial assistant engine."""

from __future__ import annotations

from decimal import Decimal

from financial_bot.analytics import build_snapshot, money, percent
from financial_bot.models import BotResponse, FinancialSnapshot, Transaction


class FinancialBot:
    """Answer finance questions using local transaction analysis."""

    def answer(self, question: str, transactions: list[Transaction]) -> BotResponse:
        """Return a structured answer for a user question."""

        normalized_question = question.casefold().strip()
        if not transactions:
            return BotResponse(
                intent="onboarding",
                answer=(
                    "I do not have any transactions yet. Upload a CSV with date, "
                    "description, and amount columns so I can analyze your cash flow."
                ),
                next_steps=(
                    "Export recent bank or card activity as CSV.",
                    "Use positive amounts for income and negative amounts for spending.",
                ),
            )

        snapshot = build_snapshot(transactions)
        intent = _detect_intent(normalized_question)

        if intent == "categories":
            return self._category_answer(snapshot)
        if intent == "budget":
            return self._budget_answer(snapshot)
        if intent == "unusual":
            return self._unusual_answer(snapshot)
        if intent == "savings":
            return self._savings_answer(snapshot)
        return self._summary_answer(snapshot)

    def _summary_answer(self, snapshot: FinancialSnapshot) -> BotResponse:
        savings_rate = (
            percent(snapshot.savings_rate)
            if snapshot.savings_rate is not None
            else "not available without income"
        )
        answer = (
            f"I reviewed {snapshot.transaction_count} transactions. "
            f"Income was {money(snapshot.income)}, spending was "
            f"{money(snapshot.expenses)}, and net cash flow was "
            f"{money(snapshot.net_cash_flow)}. Savings rate is {savings_rate}."
        )
        highlights = (
            _cash_flow_highlight(snapshot),
            _top_category_highlight(snapshot),
        )
        return BotResponse(
            intent="summary",
            answer=answer,
            highlights=tuple(highlight for highlight in highlights if highlight),
            next_steps=_default_next_steps(snapshot),
        )

    def _category_answer(self, snapshot: FinancialSnapshot) -> BotResponse:
        if not snapshot.spending_by_category:
            return BotResponse(
                intent="categories",
                answer="I did not find any spending transactions to categorize.",
            )

        lines = [
            f"{spend.category}: {money(spend.amount)} across "
            f"{spend.transaction_count} transaction(s)"
            for spend in snapshot.spending_by_category[:6]
        ]
        return BotResponse(
            intent="categories",
            answer="Your largest spending categories are:\n- " + "\n- ".join(lines),
            highlights=(_top_category_highlight(snapshot),),
            next_steps=(
                "Review the top category for subscriptions, duplicate charges, or one-off purchases.",
                "Split broad categories into more specific labels if you need tighter budget control.",
            ),
        )

    def _budget_answer(self, snapshot: FinancialSnapshot) -> BotResponse:
        if not snapshot.spending_by_category:
            return BotResponse(
                intent="budget",
                answer="I need expense transactions before I can suggest budget guardrails.",
            )

        budget_lines = []
        for spend in snapshot.spending_by_category[:5]:
            target = spend.amount * Decimal("0.90")
            budget_lines.append(
                f"{spend.category}: current {money(spend.amount)}; "
                f"starter target {money(target)}"
            )

        return BotResponse(
            intent="budget",
            answer=(
                "A practical first budget is to reduce the biggest flexible "
                "categories by about 10% while protecting essentials:\n- "
                + "\n- ".join(budget_lines)
            ),
            highlights=(_cash_flow_highlight(snapshot),),
            next_steps=(
                "Mark fixed bills versus flexible spending before cutting categories.",
                "Re-run the bot after one pay cycle to compare actual spending to the targets.",
            ),
        )

    def _unusual_answer(self, snapshot: FinancialSnapshot) -> BotResponse:
        if not snapshot.unusual_expenses:
            return BotResponse(
                intent="unusual",
                answer="I did not find unusual expenses in this data set.",
                next_steps=("Scan uncategorized transactions for merchants you do not recognize.",),
            )

        lines = [
            f"{transaction.posted_at.isoformat()} - {transaction.description}: "
            f"{money(transaction.absolute_amount)} ({transaction.category})"
            for transaction in snapshot.unusual_expenses
        ]
        return BotResponse(
            intent="unusual",
            answer="These expenses stand out:\n- " + "\n- ".join(lines),
            next_steps=(
                "Confirm each charge was expected.",
                "If a charge is unfamiliar, contact the account provider promptly.",
            ),
        )

    def _savings_answer(self, snapshot: FinancialSnapshot) -> BotResponse:
        if snapshot.savings_rate is None:
            return BotResponse(
                intent="savings",
                answer="I need income transactions to calculate a savings rate.",
                next_steps=("Add paycheck or deposit rows as positive amounts.",),
            )

        answer = (
            f"Your estimated savings rate is {percent(snapshot.savings_rate)} "
            f"based on {money(snapshot.income)} of income and "
            f"{money(snapshot.expenses)} of spending."
        )
        return BotResponse(
            intent="savings",
            answer=answer,
            highlights=(_cash_flow_highlight(snapshot),),
            next_steps=_default_next_steps(snapshot),
        )


def _detect_intent(question: str) -> str:
    categories = {
        "categories": ("category", "categories", "spending", "where", "money going"),
        "budget": ("budget", "cut", "save money", "target", "plan"),
        "unusual": ("unusual", "large", "weird", "fraud", "stand out", "unexpected"),
        "savings": ("savings", "saving", "save rate", "savings rate"),
    }
    for intent, keywords in categories.items():
        if any(keyword in question for keyword in keywords):
            return intent
    return "summary"


def _cash_flow_highlight(snapshot: FinancialSnapshot) -> str:
    if snapshot.net_cash_flow > Decimal("0"):
        return f"You kept {money(snapshot.net_cash_flow)} after expenses."
    if snapshot.net_cash_flow < Decimal("0"):
        return f"Spending exceeded income by {money(abs(snapshot.net_cash_flow))}."
    return "Income and spending were exactly balanced."


def _top_category_highlight(snapshot: FinancialSnapshot) -> str:
    if not snapshot.spending_by_category:
        return ""
    top = snapshot.spending_by_category[0]
    return f"Top spending category: {top.category} at {money(top.amount)}."


def _default_next_steps(snapshot: FinancialSnapshot) -> tuple[str, ...]:
    if snapshot.net_cash_flow < Decimal("0"):
        return (
            "Review the largest categories first; reducing one large category usually beats trimming many tiny purchases.",
            "Set a short-term target to bring net cash flow back above zero.",
        )
    return (
        "Consider assigning the surplus to emergency savings, debt payoff, or goals.",
        "Keep categorizing transactions consistently so trend analysis stays useful.",
    )
