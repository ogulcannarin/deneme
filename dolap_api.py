import re
from datetime import date as DateType
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel, Field, StrictStr, ValidationError

SIZE_ORDER: dict[str, int] = {'S': 0, 'M': 1, 'L': 2}
FEE_FREE_DAYS = 3
FEE_PER_DAY = 10
LATE_AFTER_DAYS = 3
RECIPIENT_MIN = 1
RECIPIENT_MAX = 50
CODE_WIDTH = 6
_DATE_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')

ERR_NO_FREE_LOCKER = 'no free locker'
ERR_NOT_FOUND = 'parcel not found'
ERR_ALREADY_PICKED = 'already picked up'
ERR_WRONG_CODE = 'wrong code'
ERR_BEFORE_DROP = 'date before drop-off'
ERR_INVALID_DATE = 'invalid date'
ERR_INVALID_BODY = 'invalid body'


class LockerIn(BaseModel):
    size: Literal['S', 'M', 'L']


class ParcelIn(BaseModel):
    size: Literal['S', 'M', 'L']
    recipient: StrictStr = Field(min_length=RECIPIENT_MIN, max_length=RECIPIENT_MAX)
    date: StrictStr


class PickupIn(BaseModel):
    code: StrictStr
    date: StrictStr


def parse_day(value: str) -> DateType:
    # Strict YYYY-MM-DD format followed by real calendar validation.
    if not _DATE_RE.fullmatch(value):
        raise HTTPException(status_code=422, detail=ERR_INVALID_DATE)
    year, month, day = (int(part) for part in value.split('-'))
    try:
        return DateType(year, month, day)
    except ValueError:
        raise HTTPException(status_code=422, detail=ERR_INVALID_DATE)


def format_code(parcel_id: int) -> str:
    return f'{parcel_id:0{CODE_WIDTH}d}'


def late_fee(days: int) -> int:
    return max(0, (days - FEE_FREE_DAYS) * FEE_PER_DAY)


def create_app() -> FastAPI:
    app = FastAPI()
    lockers: list[dict[str, Any]] = []
    parcels: dict[int, dict[str, Any]] = {}
    locker_seq = 0
    parcel_seq = 0

    def locker_by_id(locker_id: int) -> dict[str, Any]:
        for locker in lockers:
            if locker['id'] == locker_id:
                return locker
        raise KeyError(locker_id)

    @app.post('/lockers', status_code=201)
    async def create_locker(body: LockerIn) -> dict[str, Any]:
        nonlocal locker_seq
        locker_seq += 1
        locker: dict[str, Any] = {'id': locker_seq, 'size': body.size, 'parcel_id': None}
        lockers.append(locker)
        return dict(locker)

    @app.get('/lockers')
    async def list_lockers() -> list[dict[str, Any]]:
        return [dict(locker) for locker in lockers]

    @app.post('/parcels', status_code=201)
    async def create_parcel(body: ParcelIn) -> dict[str, Any]:
        nonlocal parcel_seq
        drop_day = parse_day(body.date)
        needed = SIZE_ORDER[body.size]
        candidates = [
            item
            for item in lockers
            if item['parcel_id'] is None and SIZE_ORDER[item['size']] >= needed
        ]
        if not candidates:
            raise HTTPException(status_code=409, detail=ERR_NO_FREE_LOCKER)
        locker = min(candidates, key=lambda item: (SIZE_ORDER[item['size']], item['id']))
        parcel_seq += 1
        parcel_id = parcel_seq
        code = format_code(parcel_id)
        locker['parcel_id'] = parcel_id
        parcels[parcel_id] = {
            'id': parcel_id,
            'size': body.size,
            'recipient': body.recipient,
            'locker_id': locker['id'],
            'drop_day': drop_day,
            'code': code,
            'picked_up': False,
        }
        return {
            'id': parcel_id,
            'size': body.size,
            'recipient': body.recipient,
            'locker_id': locker['id'],
            'date': drop_day.isoformat(),
            'code': code,
        }

    @app.post('/parcels/{parcel_id}/pickup')
    async def pickup_parcel(parcel_id: int, request: Request) -> dict[str, Any]:
        parcel = parcels.get(parcel_id)
        if parcel is None:
            raise HTTPException(status_code=404, detail=ERR_NOT_FOUND)

        try:
            payload: Any = await request.json()
        except ValueError:
            payload = None
        if not isinstance(payload, dict):
            raise HTTPException(status_code=422, detail=ERR_INVALID_BODY)
        try:
            body = PickupIn(**payload)
        except ValidationError:
            raise HTTPException(status_code=422, detail=ERR_INVALID_BODY)

        pickup_day = parse_day(body.date)

        if parcel['picked_up']:
            raise HTTPException(status_code=409, detail=ERR_ALREADY_PICKED)
        if body.code != parcel['code']:
            raise HTTPException(status_code=403, detail=ERR_WRONG_CODE)
        days = (pickup_day - parcel['drop_day']).days
        if days < 0:
            raise HTTPException(status_code=422, detail=ERR_BEFORE_DROP)

        locker = locker_by_id(parcel['locker_id'])
        locker['parcel_id'] = None
        parcel['picked_up'] = True
        return {'parcel_id': parcel_id, 'days': days, 'fee': late_fee(days)}

    @app.get('/parcels')
    async def overdue_parcels(date: str = Query(...)) -> list[dict[str, Any]]:
        today = parse_day(date)
        overdue: list[dict[str, Any]] = []
        for parcel in parcels.values():
            if parcel['picked_up']:
                continue
            days = (today - parcel['drop_day']).days
            if days > LATE_AFTER_DAYS:
                overdue.append(
                    {
                        'id': parcel['id'],
                        'recipient': parcel['recipient'],
                        'locker_id': parcel['locker_id'],
                        'days': days,
                    }
                )
        overdue.sort(key=lambda entry: (-entry['days'], entry['id']))
        return overdue

    return app


app = create_app()
