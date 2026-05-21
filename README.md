# AI Financial Bot

A dependency-light, local-first Python scaffold for exploring personal cash flow
from CSV transaction exports. The bot parses transactions, fills in missing
categories with simple keyword rules, computes financial summaries, and answers
plain-English questions without external API calls, secrets, or network access.

## What it does

- Loads CSV files with required `date`, `description`, and `amount` columns.
- Supports optional `category` and `account` columns.
- Treats positive amounts as income and negative amounts as spending.
- Auto-categorizes missing categories using local keyword matching.
- Computes income, expenses, net cash flow, savings rate, category spending,
  largest expenses, and unusual expenses.
- Answers questions about summaries, category spending, budgeting, unusual
  expenses, and savings rate.

## CSV format

Required columns:

| Column | Required | Format | Notes |
| --- | --- | --- | --- |
| `date` | Yes | `YYYY-MM-DD` | Transaction posting date. |
| `description` | Yes | Text | Merchant or transaction description. |
| `amount` | Yes | Decimal number | Positive for income, negative for spending. |
| `category` | No | Text | If blank or omitted, the bot auto-categorizes. |
| `account` | No | Text | Optional account label. |

Example:

```csv
date,description,amount,category,account
2026-05-01,Salary,4200.00,Income,Checking
2026-05-04,Grocery Store,-118.42,,Checking
2026-05-18,Unexpected Car Repair,-640.00,Transportation,Checking
```

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
finance-bot --csv data/sample_transactions.csv --ask "summarize my cash flow"
```

If you do not install the package, run it directly with `PYTHONPATH`:

```bash
PYTHONPATH=src python3 -m financial_bot.cli \
  --csv data/sample_transactions.csv \
  --ask "what unusual expenses stand out?"
```

## Example questions

```bash
finance-bot --csv data/sample_transactions.csv --ask "summarize my finances"
finance-bot --csv data/sample_transactions.csv --ask "where is my spending by category?"
finance-bot --csv data/sample_transactions.csv --ask "help me make a budget"
finance-bot --csv data/sample_transactions.csv --ask "what unusual expenses do I have?"
finance-bot --csv data/sample_transactions.csv --ask "what is my savings rate?"
```

Use `--json` to print the structured response:

```bash
finance-bot --csv data/sample_transactions.csv --ask "summary" --json
```

## Development

Run the test suite:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Disclaimer

This project provides educational summaries only. It is not investment, tax,
legal, accounting, or financial planning advice. Review your own records and
consult qualified professionals before making financial decisions.
