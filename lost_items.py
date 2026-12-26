import itertools
from typing import Any


class ItemStore:
    '''In-memory store of found lost items keyed by integer id.'''

    def __init__(self) -> None:
        self._ids = itertools.count(1)
        self._items: dict[int, dict[str, Any]] = {}
        # Ids of items not yet delivered. dict.pop is atomic in CPython,
        # so only one concurrent deliver call can take a given id.
        self._pending: dict[int, bool] = {}

    def add(self, description: str) -> dict[str, Any]:
        if not isinstance(description, str) or not description.strip():
            raise ValueError('description must be a non-empty string')
        item_id = next(self._ids)
        record: dict[str, Any] = {
            'id': item_id,
            'description': description,
            'delivered': False,
        }
        self._items[item_id] = record
        self._pending[item_id] = True
        return dict(record)

    def get(self, item_id: int) -> dict[str, Any]:
        if not isinstance(item_id, int) or isinstance(item_id, bool):
            raise KeyError(item_id)
        record = self._items.get(item_id)
        if record is None:
            raise KeyError(item_id)
        return dict(record)

    def deliver(self, item_id: int) -> dict[str, Any]:
        if not isinstance(item_id, int) or isinstance(item_id, bool):
            raise KeyError(item_id)
        record = self._items.get(item_id)
        if record is None:
            raise KeyError(item_id)
        if self._pending.pop(item_id, None) is None:
            raise ValueError(f'item {item_id} is already delivered')
        record['delivered'] = True
        return dict(record)

    def list_items(self) -> list[dict[str, Any]]:
        records = list(self._items.values())
        return [dict(record) for record in records]

    def search(self, query: str) -> list[dict[str, Any]]:
        needle = query.casefold()
        return [
            record
            for record in self.list_items()
            if needle in str(record['description']).casefold()
        ]
