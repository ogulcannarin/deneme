# Expense data layer

Standard-library-only Python data layer for expense records.

## Modules

- `expense_record.py`: the `Expense` value object (id, day as YYYY-MM-DD, category as lowercase a-z letters, cents), validated at construction.
- `expense_repo.py`: `ExpenseRepo`, an in-memory repository with `add`, `delete`, `all`, `to_csv` and the `from_csv` classmethod.
- `expense_service.py`: `ExpenseService`, which records expenses and provides `month_total`, `by_category` and `largest`.

## Rules

- Invalid values raise `ValueError`; a missing id on `delete` raises `KeyError`.
- Months must be in the range 01-12 and days in the range 01-31. Calendar validity is not checked.
- CSV numeric fields accept only plain decimal digits.
