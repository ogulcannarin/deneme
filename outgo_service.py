import re

from outgo_record import Expense
from outgo_repo import ExpenseRepo

_MONTH_RE = re.compile(r'[0-9]{4}-(0[1-9]|1[0-2])')


def _check_month(month: object) -> None:
    if not isinstance(month, str) or _MONTH_RE.fullmatch(month) is None:
        raise ValueError('month must be YYYY-MM with month 01-12')


class ExpenseService:
    """Business rules over an ExpenseRepo."""

    def __init__(self, repo: ExpenseRepo) -> None:
        self._repo = repo

    @property
    def repo(self) -> ExpenseRepo:
        return self._repo

    def record(self, day: str, category: str, cents: int) -> Expense:
        existing = self._repo.all()
        next_id = max((e.id for e in existing), default=0) + 1
        expense = Expense(next_id, day, category, cents)
        self._repo.add(expense)
        return expense

    def month_total(self, month: str) -> int:
        _check_month(month)
        total = 0
        for e in self._repo.all():
            if e.day[:7] == month:
                total += e.cents
        return total

    def by_category(self, month: str) -> dict[str, int]:
        _check_month(month)
        totals: dict[str, int] = {}
        for e in self._repo.all():
            if e.day[:7] == month:
                totals[e.category] = totals.get(e.category, 0) + e.cents
        return totals

    def largest(self, n: int) -> list[Expense]:
        if isinstance(n, bool) or not isinstance(n, int):
            raise ValueError('n must be an integer')
        if n < 0:
            raise ValueError('n must be >= 0')
        ordered = sorted(self._repo.all(), key=lambda e: (-e.cents, e.id))
        return ordered[:n]
