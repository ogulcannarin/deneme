import re

from expense_record import Expense
from expense_repo import ExpenseRepo

_MONTH_PATTERN = re.compile('([0-9]{4})-([0-9]{2})')


def _check_month(month: str) -> None:
    if not isinstance(month, str):
        raise ValueError('month must be a string in YYYY-MM format')
    match = _MONTH_PATTERN.fullmatch(month)
    if match is None:
        raise ValueError('month must be in YYYY-MM format')
    if not 1 <= int(match.group(2)) <= 12:
        raise ValueError('month number must be between 01 and 12')


class ExpenseService:
    def __init__(self, repo: ExpenseRepo) -> None:
        self.repo = repo

    def record(self, day: str, category: str, cents: int) -> Expense:
        next_id = max((e.id for e in self.repo.all()), default=0) + 1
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
        if type(n) is not int or n < 0:
            raise ValueError('n must be an integer >= 0')
        if n == 0:
            return []
        ordered = sorted(self.repo.all(), key=lambda e: (-e.cents, e.id))
        return ordered[:n]
