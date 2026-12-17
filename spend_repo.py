import re

from spend_record import Expense

_HEADER = 'id,day,category,cents'
_INT_PATTERN = re.compile('-?[0-9]+')


class ExpenseRepo:
    def __init__(self) -> None:
        self._items: dict[int, Expense] = {}

    def add(self, expense: Expense) -> None:
        if expense.id in self._items:
            raise ValueError('duplicate id: {}'.format(expense.id))
        self._items[expense.id] = expense

    def remove(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def all(self) -> list[Expense]:
        return sorted(self._items.values(), key=lambda e: (e.day, e.id))

    def to_csv(self) -> str:
        lines = [_HEADER]
        for expense in sorted(self._items.values(), key=lambda e: e.id):
            lines.append('{},{},{},{}'.format(
                expense.id, expense.day, expense.category, expense.cents
            ))
        return chr(10).join(lines)

    @classmethod
    def from_csv(cls, text: str) -> 'ExpenseRepo':
        if not isinstance(text, str):
            raise ValueError('text must be a string')
        lines = text.split(chr(10))
        if not lines or lines[0] != _HEADER:
            raise ValueError('header must be exactly {}'.format(_HEADER))
        repo = cls()
        for line in lines[1:]:
            parts = line.split(',')
            if len(parts) != 4:
                raise ValueError('data row must have exactly 4 fields: {!r}'.format(line))
            id_text, day, category, cents_text = parts
            if _INT_PATTERN.fullmatch(id_text) is None:
                raise ValueError('id must be an integer: {!r}'.format(id_text))
            if _INT_PATTERN.fullmatch(cents_text) is None:
                raise ValueError('cents must be an integer: {!r}'.format(cents_text))
            expense = Expense(int(id_text), day, category, int(cents_text))
            repo.add(expense)
        return repo
