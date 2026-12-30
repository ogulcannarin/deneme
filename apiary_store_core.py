'''Shared state, validation helpers and JSON persistence for the apiary store.'''

import json
import math
import os
from datetime import date
from typing import Any

EPS = 1e-6


def clean_text(value: object, label: str) -> str:
    '''Return the stripped text, or raise ValueError if it is empty or not text.'''
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be a non-empty text')
    return value.strip()


def check_date(value: object, label: str) -> date:
    '''Return the value if it is a date, otherwise raise ValueError.'''
    if not isinstance(value, date):
        raise ValueError(f'{label} must be a date')
    return value


def check_number(value: object, label: str) -> float:
    '''Return the value as a finite float, otherwise raise ValueError.'''
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f'{label} must be a number')
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f'{label} must be a finite number')
    return number


def check_positive(value: object, label: str) -> float:
    '''Return the value as a finite float greater than 0, otherwise raise ValueError.'''
    number = check_number(value, label)
    if number <= 0:
        raise ValueError(f'{label} must be greater than 0')
    return number


class StoreCore:
    '''Holds the record lists and reads and writes them to one JSON file.'''

    def __init__(self, path: str) -> None:
        '''Remember the file path and load existing records if the file exists.'''
        self._path = path
        self._hives: list[dict[str, Any]] = []
        self._harvests: list[dict[str, Any]] = []
        self._sales: list[dict[str, Any]] = []
        self._payments: list[dict[str, Any]] = []
        if os.path.exists(path):
            self._load()

    def _load(self) -> None:
        '''Read all records from the JSON file, raising ValueError if it is unreadable.'''
        try:
            with open(self._path, encoding='utf-8') as handle:
                data = json.load(handle)
            hives = [
                {
                    'id': int(item['id']),
                    'name': str(item['name']),
                    'maintenance': [
                        {'date': date.fromisoformat(m['date']), 'note': str(m['note'])}
                        for m in item['maintenance']
                    ],
                }
                for item in data['hives']
            ]
            harvests = [
                {
                    'hive_id': int(x['hive_id']),
                    'kg': float(x['kg']),
                    'date': date.fromisoformat(x['date']),
                }
                for x in data['harvests']
            ]
            sales = [
                {
                    'buyer': str(x['buyer']),
                    'kg': float(x['kg']),
                    'price_per_kg': float(x['price_per_kg']),
                    'date': date.fromisoformat(x['date']),
                    'paid': bool(x['paid']),
                }
                for x in data['sales']
            ]
            payments = [
                {
                    'buyer': str(x['buyer']),
                    'amount': float(x['amount']),
                    'date': date.fromisoformat(x['date']),
                }
                for x in data['payments']
            ]
        except (OSError, KeyError, TypeError, ValueError) as exc:
            raise ValueError(f'data file {self._path} could not be read') from exc
        self._hives = hives
        self._harvests = harvests
        self._sales = sales
        self._payments = payments

    def _save(self) -> None:
        '''Write all records to a temporary file and atomically replace the data file.'''
        data = {
            'hives': [
                {
                    'id': hive['id'],
                    'name': hive['name'],
                    'maintenance': [
                        {'date': m['date'].isoformat(), 'note': m['note']}
                        for m in hive['maintenance']
                    ],
                }
                for hive in self._hives
            ],
            'harvests': [
                {'hive_id': x['hive_id'], 'kg': x['kg'], 'date': x['date'].isoformat()}
                for x in self._harvests
            ],
            'sales': [
                {
                    'buyer': x['buyer'],
                    'kg': x['kg'],
                    'price_per_kg': x['price_per_kg'],
                    'date': x['date'].isoformat(),
                    'paid': x['paid'],
                }
                for x in self._sales
            ],
            'payments': [
                {'buyer': x['buyer'], 'amount': x['amount'], 'date': x['date'].isoformat()}
                for x in self._payments
            ],
        }
        temp_path = self._path + '.tmp'
        with open(temp_path, 'w', encoding='utf-8') as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, self._path)

    def _find_hive(self, hive_id: object) -> dict[str, Any]:
        '''Return the hive with the given id, raising KeyError if there is none.'''
        if isinstance(hive_id, bool) or not isinstance(hive_id, int):
            raise KeyError(f'unknown hive id {hive_id}')
        for hive in self._hives:
            if hive['id'] == hive_id:
                return hive
        raise KeyError(f'unknown hive id {hive_id}')
