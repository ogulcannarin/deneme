import re

from payout_record import Expense
from payout_repo import ExpenseRepo

_MONTH_PATTERN = re.compile(r'[0-9]{4}-(?:0[1-9]|1[0-2])')


def _check_month(month: str) -> None:
    if not isinstance(month, str) or _MONTH_PATTERN.fullmatch(month) is None:
        raise ValueError('month must have the form YYYY-MM with month 01-12')


class ExpenseService:
    def __init__(self, repo: ExpenseRepo) -> None:
        self.repo = repo

    def record(self, day: str, category: str, cents: int) -> Expense:
        existing = self.repo.all()
        new_id = max((e.id for e in existing), default=0) + 1
        expense = Expense(new_id, day, category, cents)
        self.repo.add(expense)
        return expense

    def month_total(self, month: str) -> int:
        _check_month(month)
        prefix = month + '-'
        total = 0
        for expense in self.repo.all():
            if expense.day.startswith(prefix):
                total += expense.cents
        return total

    def by_category(self, month: str) -> dict[str, int]:
        _check_month(month)
        prefix = month + '-'
        totals: dict[str, int] = {}
        for expense in self.repo.all():
            if expense.day.startswith(prefix):
                totals[expense.category] = totals.get(expense.category, 0) + expense.cents
        return totals

    def largest(self, n: int) -> list[Expense]:
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            raise ValueError('n must be an integer >= 0')
        ordered = sorted(self.repo.all(), key=lambda e: (-e.cents, e.id))
        return ordered[:n]
