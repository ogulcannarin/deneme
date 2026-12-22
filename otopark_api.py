# In-memory parking lot REST API built with FastAPI.
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

_TIME_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}')
_TIME_FORMAT = '%Y-%m-%dT%H:%M'
_MIN_PLATE_LENGTH = 2
_MAX_PLATE_LENGTH = 15
_FREE_MINUTES = 15
_HOUR_FEE = 40
_DAY_CAP = 200
_MINUTES_PER_DAY = 1440


class EntryRequest(BaseModel):
    plate: str
    time: str


class ExitRequest(BaseModel):
    plate: str
    time: str


@dataclass
class Visit:
    id: int
    plate: str
    entry_time: str
    entry_dt: datetime
    exit_time: str | None = None
    exit_dt: datetime | None = None
    minutes: int | None = None
    fee: int | None = None


def normalize_plate(raw: str) -> str | None:
    # Remove all whitespace, uppercase, then check length and character classes.
    compact = ''.join(raw.split()).upper()
    if not (_MIN_PLATE_LENGTH <= len(compact) <= _MAX_PLATE_LENGTH):
        return None
    if not all(ch.isalpha() or ch.isdecimal() for ch in compact):
        return None
    return compact


def parse_time(raw: str) -> datetime | None:
    # Strict format, no timezone, real calendar date. The server clock is never used.
    if not _TIME_RE.fullmatch(raw):
        return None
    try:
        return datetime.strptime(raw, _TIME_FORMAT)
    except ValueError:
        return None


def calculate_fee(minutes: int) -> int:
    if minutes <= _FREE_MINUTES:
        return 0
    full_days, rest = divmod(minutes, _MINUTES_PER_DAY)
    fee = full_days * _DAY_CAP
    if rest > 0:
        started_hours = -(-rest // 60)
        fee += min(_DAY_CAP, started_hours * _HOUR_FEE)
    return fee


def _visit_view(visit: Visit) -> dict[str, Any]:
    return {
        'id': visit.id,
        'plate': visit.plate,
        'entry_time': visit.entry_time,
        'exit_time': visit.exit_time,
        'minutes': visit.minutes,
        'fee': visit.fee,
    }


def _require_plate(raw: str) -> str:
    plate = normalize_plate(raw)
    if plate is None:
        raise HTTPException(status_code=422, detail='invalid plate')
    return plate


def _require_time(raw: str) -> datetime:
    moment = parse_time(raw)
    if moment is None:
        raise HTTPException(status_code=422, detail='invalid time')
    return moment


def create_app(capacity: int = 20) -> FastAPI:
    if capacity < 0:
        raise ValueError('capacity must be non-negative')

    application = FastAPI(title='Otopark API')
    visits: list[Visit] = []
    open_visits: dict[str, Visit] = {}
    visit_ids = itertools.count(1)

    @application.post('/entries', status_code=201)
    async def create_entry(body: EntryRequest) -> dict[str, Any]:
        plate = _require_plate(body.plate)
        _require_time(body.time)
        if plate in open_visits:
            raise HTTPException(status_code=409, detail='already inside')
        if len(open_visits) >= capacity:
            raise HTTPException(status_code=409, detail='full')
        visit = Visit(
            id=next(visit_ids),
            plate=plate,
            entry_time=body.time,
            entry_dt=_require_time(body.time),
        )
        visits.append(visit)
        open_visits[plate] = visit
        return {'id': visit.id, 'plate': plate, 'entry_time': visit.entry_time}

    @application.post('/exits')
    async def create_exit(body: ExitRequest) -> dict[str, Any]:
        plate = _require_plate(body.plate)
        exit_dt = _require_time(body.time)
        visit = open_visits.get(plate)
        if visit is None:
            raise HTTPException(status_code=404, detail='not inside')
        if exit_dt < visit.entry_dt:
            raise HTTPException(status_code=422, detail='exit before entry')
        minutes = int((exit_dt - visit.entry_dt).total_seconds()) // 60
        visit.exit_time = body.time
        visit.exit_dt = exit_dt
        visit.minutes = minutes
        visit.fee = calculate_fee(minutes)
        open_visits.pop(plate, None)
        return _visit_view(visit)

    @application.get('/status')
    async def get_status() -> dict[str, Any]:
        occupied = len(open_visits)
        return {
            'capacity': capacity,
            'occupied': occupied,
            'free': capacity - occupied,
            'plates': sorted(open_visits),
        }

    @application.get('/vehicles/{plate}/visits')
    async def get_visits(plate: str) -> list[dict[str, Any]]:
        key = normalize_plate(plate)
        found = [v for v in visits if v.plate == key] if key is not None else []
        if not found:
            raise HTTPException(status_code=404, detail='unknown vehicle')
        return [_visit_view(v) for v in found]

    return application


app = create_app()
