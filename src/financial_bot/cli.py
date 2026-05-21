"""Command-line interface for the financial bot."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from financial_bot.advisor import FinancialBot
from financial_bot.loader import CSVValidationError, load_transactions


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        transactions = load_transactions(args.csv)
    except (CSVValidationError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    bot = FinancialBot()
    response = bot.answer(args.ask, transactions)

    if args.json:
        print(json.dumps(asdict(response), indent=2))
    else:
        _print_response(response)
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="finance-bot",
        description="Analyze transaction CSVs and answer financial questions.",
    )
    parser.add_argument(
        "--csv",
        required=True,
        type=Path,
        help="Path to a transaction CSV file.",
    )
    parser.add_argument(
        "--ask",
        required=True,
        help="Question to ask, such as 'summarize my cash flow'.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the structured response as JSON.",
    )
    return parser


def _print_response(response) -> None:
    print(response.answer)
    if response.highlights:
        print("\nHighlights:")
        for item in response.highlights:
            print(f"- {item}")
    if response.next_steps:
        print("\nNext steps:")
        for item in response.next_steps:
            print(f"- {item}")
    print(f"\nNote: {response.disclaimer}")


if __name__ == "__main__":
    raise SystemExit(main())
