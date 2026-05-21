"""CSV loading and validation."""

from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

from financial_bot.categorizer import categorize
from financial_bot.models import Transaction


REQUIRED_COLUMNS = {"date", "description", "amount"}


class CSVValidationError(ValueError):
    """Raised when a transaction CSV cannot be parsed safely."""


def load_transactions(path: str | Path) -> list[Transaction]:
    """Load transactions from a CSV file."""

    csv_path = Path(path)
    with csv_path.open(newline="", encoding="utf-8-sig") as handle:
        return parse_transactions(handle)


def parse_transactions(rows: Iterable[str]) -> list[Transaction]:
    """Parse transactions from CSV rows."""

    reader = csv.DictReader(rows)
    if reader.fieldnames is None:
        raise CSVValidationError("CSV file is empty or missing a header row.")

    normalized_fields = {field.strip().casefold() for field in reader.fieldnames}
    missing = REQUIRED_COLUMNS - normalized_fields
    if missing:
        expected = ", ".join(sorted(REQUIRED_COLUMNS))
        raise CSVValidationError(
            f"Missing required column(s): {', '.join(sorted(missing))}. "
            f"Expected at least: {expected}."
        )

    transactions: list[Transaction] = []
    for row_number, row in enumerate(reader, start=2):
        normalized_row = {
            (key or "").strip().casefold(): (value or "").strip()
            for key, value in row.items()
        }
        if not any(normalized_row.values()):
            continue
        transactions.append(_parse_row(normalized_row, row_number))

    return transactions


def _parse_row(row: dict[str, str], row_number: int) -> Transaction:
    try:
        posted_at = date.fromisoformat(row["date"])
    except ValueError as exc:
        raise CSVValidationError(
            f"Row {row_number}: date must use YYYY-MM-DD format."
        ) from exc

    description = row["description"]
    if not description:
        raise CSVValidationError(f"Row {row_number}: description is required.")

    try:
        amount = Decimal(row["amount"])
    except (InvalidOperation, KeyError) as exc:
        raise CSVValidationError(
            f"Row {row_number}: amount must be a valid decimal number."
        ) from exc

    category = row.get("category") or categorize(description, amount > Decimal("0"))
    account = row.get("account") or None

    return Transaction(
        posted_at=posted_at,
        description=description,
        amount=amount,
        category=category,
        account=account,
    )
