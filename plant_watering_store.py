'''Plant watering store: per-plant intervals and last watering dates, saved as JSON.'''

from __future__ import annotations

import dataclasses
import json
import os
import re
import tempfile
from datetime import date, timedelta
from typing import Any, Optional, Union

__all__ = ['Plant', 'PlantTracker', 'normalize_name', 'parse_date']

_DATE_RE = re.compile('[0-9]{4}-[0-9]{2}-[0-9]{2}')
FORMAT_VERSION = 1


def normalize_name(name: str) -> str:
    '''Strip ends and collapse inner whitespace; matching is otherwise exact.'''
    if not isinstance(name, str):
        raise TypeError('Bitki adı metin olmalı.')
    cleaned = ' '.join(name.split())
    if not cleaned:
        raise ValueError('Bitki adı boş olamaz.')
    return cleaned


def parse_date(text: str) -> date:
    '''Parse a strict YYYY-MM-DD date string.'''
    if not isinstance(text, str) or _DATE_RE.fullmatch(text) is None:
        raise ValueError(f"Geçersiz tarih '{text}': YYYY-MM-DD biçiminde olmalı.")
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"Geçersiz tarih '{text}': {exc}") from exc


@dataclasses.dataclass
class Plant:
    '''A plant with its watering interval in days and its last watering date.'''

    name: str
    interval_days: int
    last_watered: Optional[date] = None


class PlantTracker:
    '''Tracks plants and their watering dates, persisting every change to a JSON file.'''

    def __init__(self, path: Union[str, os.PathLike]) -> None:
        self._path: str = os.fspath(path)
        self._plants: dict[str, Plant] = {}
        self._load()

    @property
    def path(self) -> str:
        return self._path

    def add_plant(self, name: str, interval_days: int) -> None:
        key = normalize_name(name)
        if isinstance(interval_days, bool) or not isinstance(interval_days, int):
            raise TypeError('Sulama aralığı tam sayı olmalı.')
        if interval_days < 1:
            raise ValueError('Sulama aralığı en az 1 gün olmalı.')
        if key in self._plants:
            raise ValueError(f'Bu bitki zaten kayıtlı: {key}')
        self._plants[key] = Plant(key, interval_days, None)
        self._save()

    def water(self, name: str, when: date) -> None:
        plant = self._get(name)
        if not isinstance(when, date):
            raise TypeError('Sulama tarihi datetime.date olmalı.')
        plant.last_watered = when
        self._save()

    def last_watered(self, name: str) -> Optional[date]:
        return self._get(name).last_watered

    def due(self, on: date) -> list[str]:
        if not isinstance(on, date):
            raise TypeError('Kontrol tarihi datetime.date olmalı.')
        result: list[str] = []
        for plant in self._plants.values():
            if plant.last_watered is None:
                result.append(plant.name)
                continue
            threshold = plant.last_watered + timedelta(days=plant.interval_days)
            if on >= threshold:
                result.append(plant.name)
        return result

    def plants(self) -> list[Plant]:
        '''Return copies of all plants in insertion order.'''
        return [dataclasses.replace(p) for p in self._plants.values()]

    def _get(self, name: str) -> Plant:
        key = normalize_name(name)
        try:
            return self._plants[key]
        except KeyError:
            raise KeyError(key) from None

    def _save(self) -> None:
        payload = {
            'version': FORMAT_VERSION,
            'plants': [self._to_record(p) for p in self._plants.values()],
        }
        text = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
        directory = os.path.dirname(os.path.abspath(self._path))
        os.makedirs(directory, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix='plants-', suffix='.tmp')
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, self._path)

    @staticmethod
    def _to_record(plant: Plant) -> dict[str, Any]:
        last = plant.last_watered.isoformat() if plant.last_watered is not None else None
        return {
            'name': plant.name,
            'interval_days': plant.interval_days,
            'last_watered': last,
        }

    def _load(self) -> None:
        if not os.path.exists(self._path):
            return
        try:
            with open(self._path, encoding='utf-8') as handle:
                raw = json.load(handle)
        except json.JSONDecodeError as exc:
            raise ValueError(f'Veri dosyası bozuk (geçersiz JSON): {self._path}') from exc
        for plant in self._parse_payload(raw):
            self._plants[plant.name] = plant

    def _parse_payload(self, raw: Any) -> list[Plant]:
        if not isinstance(raw, dict) or not isinstance(raw.get('plants'), list):
            raise ValueError(f'Veri dosyası beklenen yapıda değil: {self._path}')
        seen: dict[str, Plant] = {}
        for record in raw['plants']:
            if not isinstance(record, dict):
                raise ValueError(f'Veri dosyasında geçersiz kayıt: {self._path}')
            name = record.get('name')
            interval = record.get('interval_days')
            last = record.get('last_watered')
            if not isinstance(name, str) or isinstance(interval, bool) or not isinstance(interval, int):
                raise ValueError(f'Veri dosyasında geçersiz kayıt: {self._path}')
            if interval < 1:
                raise ValueError(f'Veri dosyasında geçersiz sulama aralığı: {self._path}')
            key = normalize_name(name)
            if key in seen:
                raise ValueError(f'Veri dosyasında yinelenen bitki: {key}')
            last_date = None if last is None else parse_date(last)
            seen[key] = Plant(key, interval, last_date)
        return list(seen.values())
