'''Bouquet recipes (flower counts per bouquet) stored in the shared SQLite file.'''
from __future__ import annotations

import sqlite3
from collections.abc import Iterable, Mapping
from typing import Any, Dict, Optional, Tuple, Union

from flower_stock import check_int, check_name, init_schema, open_connection, transaction


class Recipes:
    '''Named bouquet recipes kept in the same database file as the stock.'''

    def __init__(self, path: Any, connection: Optional[sqlite3.Connection] = None) -> None:
        if connection is None:
            connection = open_connection(path)
        init_schema(connection)
        self._conn = connection

    def define(self, name: str, parts: Union[Mapping, Iterable]) -> None:
        '''Store the recipe, replacing any recipe with the same name.'''
        recipe = check_name(name, 'recipe name')
        items = parts.items() if isinstance(parts, Mapping) else parts
        clean: Dict[str, int] = {}
        for flower, count in items:
            clean[check_name(flower, 'flower')] = check_int(count, 'flower count', 1)
        if not clean:
            raise ValueError('a recipe needs at least one flower')
        with transaction(self._conn):
            self._conn.execute('DELETE FROM recipes WHERE name = ?', (recipe,))
            self._conn.executemany(
                'INSERT INTO recipes (name, flower, quantity) VALUES (?, ?, ?)',
                [(recipe, flower, count) for flower, count in clean.items()],
            )

    def get(self, name: str) -> Dict[str, int]:
        '''Return the recipe as {flower: count}; KeyError if it does not exist.'''
        rows: Iterable[Tuple[str, int]] = self._conn.execute(
            'SELECT flower, quantity FROM recipes WHERE name = ? ORDER BY flower',
            (name,),
        ).fetchall()
        result = {str(flower): int(quantity) for flower, quantity in rows}
        if not result:
            raise KeyError(name)
        return result
