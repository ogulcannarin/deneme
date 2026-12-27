from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

try:
    from .shift_book import Shift, ShiftBook
except ImportError:
    from shift_book import Shift, ShiftBook


class ShiftCreate(BaseModel):
    event: str
    start: datetime
    end: datetime
    capacity: int = Field(..., ge=1)


class SignupRequest(BaseModel):
    volunteer: str = Field(..., min_length=1)


book = ShiftBook()
app = FastAPI(title='Gonullu Vardiya API')


def _payload(shift: Shift) -> dict[str, Any]:
    return {
        'id': shift.id,
        'event': shift.event,
        'start': shift.start.isoformat(),
        'end': shift.end.isoformat(),
        'capacity': shift.capacity,
        'volunteers': list(shift.volunteers),
    }


@app.post('/shifts', status_code=201)
async def create_shift(body: ShiftCreate) -> dict[str, Any]:
    try:
        shift_id = book.open_shift(body.event, body.start, body.end, body.capacity)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _payload(book.get(shift_id))


@app.get('/shifts/{shift_id}')
async def get_shift(shift_id: int) -> dict[str, Any]:
    try:
        shift = book.get(shift_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc.args[0])) from exc
    return _payload(shift)


@app.post('/shifts/{shift_id}/signup')
async def sign_up(shift_id: int, body: SignupRequest) -> dict[str, Any]:
    try:
        book.sign_up(shift_id, body.volunteer)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc.args[0])) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return _payload(book.get(shift_id))


@app.delete('/shifts/{shift_id}/signup/{name}')
async def withdraw(shift_id: int, name: str) -> dict[str, Any]:
    try:
        book.withdraw(shift_id, name)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc.args[0])) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _payload(book.get(shift_id))
