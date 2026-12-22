"""In-memory meeting room booking REST API built with FastAPI."""

import re
from datetime import datetime, timedelta
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field, StrictInt, StrictStr, field_validator

TIME_FORMAT = '%Y-%m-%dT%H:%M'
DATE_FORMAT = '%Y-%m-%d'
TIME_PATTERN = re.compile('[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}')
DATE_PATTERN = re.compile('[0-9]{4}-[0-9]{2}-[0-9]{2}')


def parse_stamp(value: str) -> datetime:
    if TIME_PATTERN.fullmatch(value) is None:
        raise ValueError('time must be in the form YYYY-MM-DDTHH:MM')
    return datetime.strptime(value, TIME_FORMAT)


def format_stamp(value: datetime) -> str:
    return value.strftime(TIME_FORMAT)


def parse_day(value: str) -> datetime:
    if DATE_PATTERN.fullmatch(value) is None:
        raise HTTPException(status_code=422, detail='date must be YYYY-MM-DD')
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail='invalid date') from exc


class RoomIn(BaseModel):
    name: StrictStr
    capacity: StrictInt = Field(..., ge=1, le=500)

    @field_validator('name')
    @classmethod
    def _check_name(cls, value: str) -> str:
        stripped = value.strip()
        if not 1 <= len(stripped) <= 50:
            raise ValueError('name must be 1-50 characters after trimming')
        return stripped


class BookingIn(BaseModel):
    title: StrictStr
    start: StrictStr
    end: StrictStr
    attendees: StrictInt = Field(..., ge=1)

    @field_validator('title')
    @classmethod
    def _check_title(cls, value: str) -> str:
        if not value.strip():
            raise ValueError('title must not be blank')
        return value

    @field_validator('start', 'end')
    @classmethod
    def _check_stamp(cls, value: str) -> str:
        parse_stamp(value)
        return value


def booking_view(record: dict[str, Any]) -> dict[str, Any]:
    return {
        'id': record['id'],
        'room_id': record['room_id'],
        'title': record['title'],
        'start': format_stamp(record['start']),
        'end': format_stamp(record['end']),
        'attendees': record['attendees'],
    }


def create_app() -> FastAPI:
    app = FastAPI(title='Meeting Room Booking API')
    rooms: dict[int, dict[str, Any]] = {}
    bookings: dict[int, dict[str, Any]] = {}
    counters: dict[str, int] = {'room': 0, 'booking': 0}

    @app.post('/rooms', status_code=201)
    async def create_room(body: RoomIn) -> dict[str, Any]:
        key = body.name.casefold()
        for existing in rooms.values():
            if existing['name'].casefold() == key:
                raise HTTPException(status_code=409, detail='room exists')
        counters['room'] += 1
        room: dict[str, Any] = {
            'id': counters['room'],
            'name': body.name,
            'capacity': body.capacity,
        }
        rooms[room['id']] = room
        return dict(room)

    @app.get('/rooms')
    async def list_rooms(
        min_capacity: Optional[int] = Query(default=None),
    ) -> list[dict[str, Any]]:
        selected = [
            room for room in rooms.values()
            if min_capacity is None or room['capacity'] >= min_capacity
        ]
        selected.sort(key=lambda room: (room['capacity'], room['id']))
        return [dict(room) for room in selected]

    @app.post('/rooms/{room_id}/bookings', status_code=201)
    async def create_booking(room_id: int, body: BookingIn) -> dict[str, Any]:
        start = parse_stamp(body.start)
        end = parse_stamp(body.end)
        if end <= start:
            raise HTTPException(status_code=422, detail='end must be after start')
        room = rooms.get(room_id)
        if room is None:
            raise HTTPException(status_code=404, detail='room not found')
        if body.attendees > room['capacity']:
            raise HTTPException(status_code=409, detail='room too small')
        for other in bookings.values():
            if other['room_id'] != room_id:
                continue
            if other['start'] < end and start < other['end']:
                raise HTTPException(status_code=409, detail='time conflict')
        counters['booking'] += 1
        record: dict[str, Any] = {
            'id': counters['booking'],
            'room_id': room_id,
            'title': body.title,
            'start': start,
            'end': end,
            'attendees': body.attendees,
        }
        bookings[record['id']] = record
        return booking_view(record)

    @app.get('/rooms/{room_id}/bookings')
    async def list_room_bookings(
        room_id: int,
        date: Optional[str] = Query(default=None),
    ) -> list[dict[str, Any]]:
        day_start: Optional[datetime] = None
        day_end: Optional[datetime] = None
        if date is not None:
            day_start = parse_day(date)
            day_end = day_start + timedelta(days=1)
        if room_id not in rooms:
            raise HTTPException(status_code=404, detail='room not found')
        selected: list[dict[str, Any]] = []
        for record in bookings.values():
            if record['room_id'] != room_id:
                continue
            if day_start is not None and day_end is not None:
                if not (record['start'] < day_end and day_start < record['end']):
                    continue
            selected.append(record)
        selected.sort(key=lambda record: (record['start'], record['id']))
        return [booking_view(record) for record in selected]

    @app.delete('/bookings/{booking_id}', status_code=204)
    async def delete_booking(booking_id: int) -> Response:
        if booking_id not in bookings:
            raise HTTPException(status_code=404, detail='booking not found')
        bookings.pop(booking_id)
        return Response(status_code=204)

    return app


app = create_app()
