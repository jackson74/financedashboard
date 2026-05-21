from __future__ import annotations

import io
import unittest
from decimal import Decimal

from financial_bot.loader import CSVValidationError, parse_transactions


class ParseTransactionsTest(unittest.TestCase):
    def test_parses_required_and_optional_columns(self) -> None:
        csv_data = io.StringIO(
            "date,description,amount,category,account\n"
            "2026-05-01,Salary,4200.00,Income,Checking\n"
            "2026-05-04,Grocery Store,-118.42,Food,Credit Card\n"
        )

        transactions = parse_transactions(csv_data)

        self.assertEqual(2, len(transactions))
        self.assertEqual("Salary", transactions[0].description)
        self.assertEqual(Decimal("4200.00"), transactions[0].amount)
        self.assertTrue(transactions[0].is_income)
        self.assertEqual("Checking", transactions[0].account)
        self.assertEqual("Food", transactions[1].category)
        self.assertTrue(transactions[1].is_expense)

    def test_auto_categorizes_missing_category(self) -> None:
        csv_data = io.StringIO(
            "date,description,amount,category\n"
            "2026-05-06,Gas Station,-48.10,\n"
            "2026-05-07,Payroll Deposit,500.00,\n"
        )

        transactions = parse_transactions(csv_data)

        self.assertEqual("Transportation", transactions[0].category)
        self.assertEqual("Income", transactions[1].category)

    def test_requires_expected_columns(self) -> None:
        csv_data = io.StringIO("date,description\n2026-05-01,Salary\n")

        with self.assertRaisesRegex(CSVValidationError, "Missing required"):
            parse_transactions(csv_data)

    def test_rejects_invalid_rows(self) -> None:
        invalid_date = io.StringIO(
            "date,description,amount\n05/01/2026,Salary,4200.00\n"
        )
        invalid_amount = io.StringIO(
            "date,description,amount\n2026-05-01,Salary,not-a-number\n"
        )

        with self.assertRaisesRegex(CSVValidationError, "YYYY-MM-DD"):
            parse_transactions(invalid_date)
        with self.assertRaisesRegex(CSVValidationError, "valid decimal"):
            parse_transactions(invalid_amount)


if __name__ == "__main__":
    unittest.main()
