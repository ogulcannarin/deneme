import re

from outgo_record import Expense

_HEADER = 'id,day,category,cents'
_INT_RE = re.compile(r'[0-9]+')


class ExpenseRepo:
    """In-memory expense store keyed by id."""

    def __init__(self) -> None:
        self._items: dict[int, Expense] = {}

    def add(self, expense: Expense) -> None:
        if not isinstance(expense, Expense):
            raise TypeError('expense must be an Expense instance')
        if expense.id in self._items:
            raise ValueError(f'duplicate id: {expense.id}')
        self._items[expense.id] = expense

    def remove(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def all(self) -> list[Expense]:
        return sorted(self._items.values(), key=lambda e: (e.day, e.id))

    def to_csv(self) -> str:
        lines = [_HEADER]
        for e in self.all():
            lines.append(f'{e.id},{e.day},{e.category},{e.cents}')
        return '\n'.join(lines)

    @classmethod
    def from_csv(cls, text: str) -> 'ExpenseRepo':
        if not isinstance(text, str):
            raise ValueError('text must be a str')
        lines = text.split('\n')
        if lines[0] != _HEADER:
            raise ValueError('invalid CSV header')
        repo = cls()
        for line in lines[1:]:
            fields = line.split(',')
            if len(fields) != 4:
                raise ValueError('each data row must have exactly 4 fields')
            raw_id, day, category, raw_cents = fields
            if _INT_RE.fullmatch(raw_id) is None or _INT_RE.fullmatch(raw_cents) is None:
                raise ValueError('id and cents must be integers')
            repo.add(Expense(int(raw_id), day, category, int(raw_cents)))
        return repo
