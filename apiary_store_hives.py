'''Hive registration, maintenance log and the not-checked-since query.'''

from datetime import date, timedelta
from typing import Any

from apiary_store_core import check_date, clean_text


class HivesMixin:
    '''Hive section of the store: registration, maintenance and idle queries.'''

    def add_hive(self, name: str) -> int:
        '''Register a hive with a unique non-empty name and return its new id.'''
        clean = clean_text(name, 'hive name')
        if any(hive['name'] == clean for hive in self._hives):
            raise ValueError(f'a hive named {clean} already exists')
        new_id = max((hive['id'] for hive in self._hives), default=0) + 1
        self._hives.append({'id': new_id, 'name': clean, 'maintenance': []})
        self._save()
        return new_id

    def add_maintenance(self, hive_id: int, day: date, note: str) -> None:
        '''Log a maintenance entry for an existing hive; KeyError if the hive is unknown.'''
        hive = self._find_hive(hive_id)
        check_date(day, 'maintenance date')
        clean = clean_text(note, 'maintenance note')
        hive['maintenance'].append({'date': day, 'note': clean})
        self._save()

    def hives_info(self) -> list[dict[str, Any]]:
        '''Return one row per hive with its id, name and latest maintenance (or None).'''
        rows: list[dict[str, Any]] = []
        for hive in sorted(self._hives, key=lambda h: h['id']):
            if hive['maintenance']:
                last = max(hive['maintenance'], key=lambda m: m['date'])
                rows.append({
                    'id': hive['id'],
                    'name': hive['name'],
                    'last_date': last['date'],
                    'last_note': last['note'],
                })
            else:
                rows.append({
                    'id': hive['id'],
                    'name': hive['name'],
                    'last_date': None,
                    'last_note': '',
                })
        return rows

    def hives_not_checked_since(self, days: int, today: date) -> list[str]:
        '''Return names of hives whose latest maintenance is before today minus days, or never.'''
        if isinstance(days, bool) or not isinstance(days, int):
            raise ValueError('days must be a whole number')
        if days < 0:
            raise ValueError('days must not be negative')
        check_date(today, 'today')
        try:
            cutoff = today - timedelta(days=days)
        except OverflowError:
            cutoff = date.min
        names: list[str] = []
        for hive in sorted(self._hives, key=lambda h: h['id']):
            if not hive['maintenance'] or max(m['date'] for m in hive['maintenance']) < cutoff:
                names.append(hive['name'])
        return names
