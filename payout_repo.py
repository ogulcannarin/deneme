import re

from payout_record import Expense

CSV_HEADER = 'id,day,category,cents'
_PLAIN_DIGITS = re.compile(r'[0-9]+')


class ExpenseRepo:
    def __init__(self) -> None:
        self._items: dict[int, Expense] = {}

    def add(self, expense: Expense) -> None:
        if not isinstance(expense, Expense):
            raise TypeError('expense must be an Expense instance')
        if expense.id in self._items:
            raise ValueError('duplicate expense id: {}'.format(expense.id))
        self._items[expense.id] = expense

    def remove(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def all(self) -> list[Expense]:
        return sorted(self._items.values(), key=lambda e: (e.day, e.id))

    def to_csv(self) -> str:
        lines = [CSV_HEADER]
        for expense in sorted(self._items.values(), key=lambda e: e.id):
            lines.append(f'{expense.id},{expense.day},{expense.category},{expense.cents}')
        return '\n'.join(lines)

    @classmethod
    def from_csv(cls, text: str) -> 'ExpenseRepo':
        if not isinstance(text, str):
            raise ValueError('CSV input must be a string')
        lines = text.split('\n')
        if lines[0] != CSV_HEADER:
            raise ValueError('unexpected CSV header')
        repo = cls()
        for line in lines[1:]:
            fields = line.split(',')
            if len(fields) != 4:
                raise ValueError('each CSV row must have exactly 4 fields')
            raw_id, day, category, raw_cents = fields
            if _PLAIN_DIGITS.fullmatch(raw_id) is None:
                raise ValueError('id must consist of plain decimal digits')
            if _PLAIN_DIGITS.fullmatch(raw_cents) is None:
                raise ValueError('cents must consist of plain decimal digits')
            repo.add(Expense(int(raw_id), day, category, int(raw_cents)))
        return repo
