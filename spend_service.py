import re

from spend_record import Expense
from spend_repo import ExpenseRepo

_MONTH_PATTERN = re.compile('[0-9]{4}-(0[1-9]|1[0-2])')


def _check_month(month: object) -> str:
    if not isinstance(month, str) or _MONTH_PATTERN.fullmatch(month) is None:
        raise ValueError('month must have the form YYYY-MM with month 01-12')
    return month


class ExpenseService:
    def __init__(self, repo: ExpenseRepo) -> None:
        self.repo = repo

    def record(self, day: str, category: str, cents: int) -> Expense:
        existing = self.repo.all()
        next_id = max((e.id for e in existing), default=0) + 1
        expense = Expense(next_id, day, category, cents)
        self.repo.add(expense)
        return expense

    def month_total(self, month: str) -> int:
        _check_month(month)
        return sum(e.cents for e in self.repo.all() if e.day[:7] == month)

    def by_category(self, month: str) -> dict[str, int]:
        _check_month(month)
        totals: dict[str, int] = {}
        for e in self.repo.all():
            if e.day[:7] == month:
                totals[e.category] = totals.get(e.category, 0) + e.cents
        return totals

    def largest(self, n: int) -> list[Expense]:
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError('n must be an integer >= 0')
        ordered = sorted(self.repo.all(), key=lambda e: (-e.cents, e.id))
        return ordered[:n]
