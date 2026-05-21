"""Simple keyword categorization for transaction descriptions."""

from __future__ import annotations


KEYWORD_CATEGORIES: dict[str, tuple[str, ...]] = {
    "Housing": (
        "rent",
        "mortgage",
        "property management",
        "apartment",
    ),
    "Utilities": (
        "electric",
        "water",
        "gas utility",
        "internet",
        "phone",
        "utility",
    ),
    "Food": (
        "grocery",
        "market",
        "restaurant",
        "cafe",
        "coffee",
        "pizza",
        "doordash",
        "ubereats",
    ),
    "Transportation": (
        "gas station",
        "fuel",
        "uber",
        "lyft",
        "transit",
        "parking",
        "auto",
    ),
    "Insurance": (
        "insurance",
        "premium",
    ),
    "Healthcare": (
        "pharmacy",
        "doctor",
        "clinic",
        "hospital",
        "dental",
    ),
    "Entertainment": (
        "netflix",
        "spotify",
        "movie",
        "concert",
        "hulu",
        "disney",
    ),
    "Shopping": (
        "amazon",
        "target",
        "walmart",
        "store",
        "shop",
    ),
    "Income": (
        "salary",
        "payroll",
        "deposit",
        "interest",
    ),
}


def categorize(description: str, amount_is_income: bool = False) -> str:
    """Return a best-effort category for a transaction description."""

    normalized = description.casefold()
    for category, keywords in KEYWORD_CATEGORIES.items():
        if any(keyword in normalized for keyword in keywords):
            return category

    if amount_is_income:
        return "Income"
    return "Uncategorized"
