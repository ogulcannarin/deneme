# Scholarship Fund Allocator

A pure Python, in-memory allocator for an annual scholarship fund. It lives in `backend/scholarship_fund.py` and has no I/O and no external dependencies.

## Usage

```python
from scholarship_fund import Fund

fund = Fund(annual_budget=12000, monthly_amount=500)
fund.add_applicant('S1', 1, 2.0)
fund.add_applicant('S2', 2, 4.0)
payments = fund.allocate()
fund.remove_student('S1', 'lost eligibility', 4)
report = fund.report()
```

## Rules

- Ranking: income level ascending (lower income first), then GPA descending, then arrival order.
- Each awarded student receives the fixed `monthly_amount` for months 1..12 while the annual budget covers it. The next applicant may be partially funded.
- `remove_student(student_id, reason, month)` accepts the reasons `'lost eligibility'` and `'left school'`. Payments from `month` onward are cancelled, and only those freed months are offered to the remaining applicants in rank order.
- `report()` returns `payments` (a list of `(student_id, month, amount)` tuples), `total_paid`, and `budget_left`.

## Errors

- `TypeError` for values of the wrong type.
- `ValueError` for invalid values, duplicate ids, invalid reasons or months, and calling `remove_student` before `allocate`.
- `KeyError` for an unknown `student_id` in `remove_student`.
