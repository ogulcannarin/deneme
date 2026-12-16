import re

from expense_record import Expense

_HEADER = 'id,day,category,cents'
_INT_PATTERN = re.compile('[0-9]+')


def _parse_int(text: str) -> int:
    if _INT_PATTERN.fullmatch(text) is None:
        raise ValueError('numeric field must contain only decimal digits')
    return int(text)


class ExpenseRepo:
    def __init__(self) -> None:
        self._items: dict[int, Expense] = {}

    def add(self, expense: Expense) -> None:
        if not isinstance(expense, Expense):
            raise TypeError('expense must be an Expense instance')
        if expense.id in self._items:
            raise ValueError('an expense with this id already exists')
        self._items[expense.id] = expense

    def delete(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def all(self) -> list[Expense]:
        return sorted(self._items.values(), key=lambda e: (e.day, e.id))

    def to_csv(self) -> str:
        rows = [_HEADER]
        for expense in sorted(self._items.values(), key=lambda e: e.id):
            rows.append(f'{expense.id},{expense.day},{expense.category},{expense.cents}')
        return '\n'.join(rows)

    @classmethod
    def from_csv(cls, text: str) -> 'ExpenseRepo':
        if not isinstance(text, str):
            raise ValueError('CSV input must be a string')
        lines = text.split('\n')
        if lines[0] != _HEADER:
            raise ValueError('CSV header must be exactly id,day,category,cents')
        repo = cls()
        for line in lines[1:]:
            fields = line.split(',')
            if len(fields) != 4:
                raise ValueError('each CSV record must have exactly 4 fields')
            expense_id = _parse_int(fields[0])
            cents = _parse_int(fields[3])
            expense = Expense(expense_id, fields[1], fields[2], cents)
            repo.add(expense)
        return repo
