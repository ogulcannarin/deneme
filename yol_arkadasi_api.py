import unicodedata
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title='Yol Arkadasi API')


class TripCreate(BaseModel):
    driver: str = Field(..., min_length=1)
    departure: str = Field(..., min_length=1)
    arrival: str = Field(..., min_length=1)
    seats: int = Field(..., ge=1)


class TripResponse(BaseModel):
    id: int
    driver: str
    departure: str
    arrival: str
    seats: int
    free_seats: int


class ReservationCreate(BaseModel):
    passenger: str = Field(..., min_length=1)


class ReservationResponse(BaseModel):
    id: int
    reservation_id: int
    trip_id: int
    passenger: str


class CancelResponse(BaseModel):
    cancelled: bool


class _Store:
    """In-memory storage for trips and reservations with id counters."""

    def __init__(self) -> None:
        """Create empty trip and reservation tables and reset the id counters."""
        self.trips: dict[int, dict[str, Any]] = {}
        self.reservations: dict[int, dict[str, Any]] = {}
        self._last_trip_id = 0
        self._last_reservation_id = 0

    def new_trip_id(self) -> int:
        """Return the next trip id."""
        self._last_trip_id += 1
        return self._last_trip_id

    def new_reservation_id(self) -> int:
        """Return the next reservation id."""
        self._last_reservation_id += 1
        return self._last_reservation_id


_store = _Store()


def _clean(value: str, field_name: str) -> str:
    """Strip surrounding whitespace from a field and reject blank values with 422.

    Returns the cleaned string.
    """
    cleaned = value.strip()
    if not cleaned:
        raise HTTPException(status_code=422, detail=f'{field_name} must not be blank')
    return cleaned


def _search_key(text: str) -> str:
    """Return a case-insensitive, accent-insensitive comparison key for text.

    NFKD decomposition splits characters such as 'İ' into a base letter plus a
    combining mark. The combining marks are dropped and the result is casefolded,
    so 'istanbul' matches 'İstanbul'.
    """
    decomposed = unicodedata.normalize('NFKD', text)
    base = ''.join(ch for ch in decomposed if not unicodedata.combining(ch))
    return base.casefold()


def _get_trip(trip_id: int) -> dict[str, Any]:
    """Return the stored trip with the given id, or raise 404 if it does not exist."""
    trip = _store.trips.get(trip_id)
    if trip is None:
        raise HTTPException(status_code=404, detail='trip not found')
    return trip


def _active_seat_count(trip_id: int) -> int:
    """Count the active reservations for a trip and return that number."""
    return sum(
        1
        for reservation in _store.reservations.values()
        if reservation['trip_id'] == trip_id and reservation['active']
    )


def _trip_view(trip: dict[str, Any]) -> dict[str, Any]:
    """Build the public response dict for a trip, including the computed free_seats."""
    free = max(0, trip['seats'] - _active_seat_count(trip['id']))
    return {
        'id': trip['id'],
        'driver': trip['driver'],
        'departure': trip['departure'],
        'arrival': trip['arrival'],
        'seats': trip['seats'],
        'free_seats': free,
    }


def _find_active_reservation(trip_id: int, passenger: str) -> Optional[dict[str, Any]]:
    """Return the active reservation of passenger on trip_id, or None if there is none."""
    for reservation in _store.reservations.values():
        if (
            reservation['trip_id'] == trip_id
            and reservation['active']
            and reservation['passenger'] == passenger
        ):
            return reservation
    return None


@app.post('/trips', status_code=201, response_model=TripResponse)
async def create_trip(payload: TripCreate) -> dict[str, Any]:
    """Create a new trip published by a driver and return it with free_seats."""
    driver = _clean(payload.driver, 'driver')
    departure = _clean(payload.departure, 'departure')
    arrival = _clean(payload.arrival, 'arrival')
    trip_id = _store.new_trip_id()
    _store.trips[trip_id] = {
        'id': trip_id,
        'driver': driver,
        'departure': departure,
        'arrival': arrival,
        'seats': payload.seats,
    }
    return _trip_view(_store.trips[trip_id])


@app.get('/trips', response_model=list[TripResponse])
async def search_trips(
    departure: Optional[str] = Query(None),
    arrival: Optional[str] = Query(None),
) -> list[dict[str, Any]]:
    """Return trips whose departure and/or arrival contain the given text.

    Matching is case-insensitive and accent-insensitive substring matching.
    When both filters are given, both must match.
    """
    departure_needle = _search_key(departure.strip()) if departure is not None else None
    arrival_needle = _search_key(arrival.strip()) if arrival is not None else None
    results: list[dict[str, Any]] = []
    for trip in _store.trips.values():
        if departure_needle is not None and departure_needle not in _search_key(trip['departure']):
            continue
        if arrival_needle is not None and arrival_needle not in _search_key(trip['arrival']):
            continue
        results.append(_trip_view(trip))
    return results


@app.post('/trips/{trip_id}/reservations', status_code=201, response_model=ReservationResponse)
async def reserve_seat(trip_id: int, payload: ReservationCreate) -> dict[str, Any]:
    """Reserve a seat for a passenger on a trip.

    The driver cannot reserve on their own trip (403). A repeat request from the same
    passenger returns the existing reservation. A full trip returns 409.
    """
    trip = _get_trip(trip_id)
    passenger = _clean(payload.passenger, 'passenger')
    if passenger == trip['driver']:
        raise HTTPException(status_code=403, detail='driver cannot reserve a seat on their own trip')

    existing = _find_active_reservation(trip_id, passenger)
    if existing is not None:
        return {
            'id': existing['id'],
            'reservation_id': existing['id'],
            'trip_id': trip_id,
            'passenger': passenger,
        }

    if _trip_view(trip)['free_seats'] <= 0:
        raise HTTPException(status_code=409, detail='no free seats left on this trip')

    reservation_id = _store.new_reservation_id()
    _store.reservations[reservation_id] = {
        'id': reservation_id,
        'trip_id': trip_id,
        'passenger': passenger,
        'active': True,
    }
    return {
        'id': reservation_id,
        'reservation_id': reservation_id,
        'trip_id': trip_id,
        'passenger': passenger,
    }


async def _cancel_reservation(
    trip_id: int,
    reservation_id: int,
    passenger: Optional[str],
    payload: Optional[ReservationCreate],
) -> dict[str, Any]:
    """Cancel an active reservation if the requester is the passenger who made it.

    Returns {'cancelled': True} on success. Raises 403 for a different passenger
    and 404 when no active reservation matches.
    """
    if payload is not None:
        raw_name = payload.passenger
    elif passenger is not None:
        raw_name = passenger
    else:
        raise HTTPException(status_code=422, detail='passenger is required')
    requester = _clean(raw_name, 'passenger')

    _get_trip(trip_id)
    reservation = _store.reservations.get(reservation_id)
    if reservation is None or reservation['trip_id'] != trip_id or not reservation['active']:
        raise HTTPException(status_code=404, detail='active reservation not found')
    if reservation['passenger'] != requester:
        raise HTTPException(status_code=403, detail='only the reserving passenger can cancel')

    reservation['active'] = False
    return {'cancelled': True}


@app.delete(
    '/trips/{trip_id}/reservations/{reservation_id}',
    response_model=CancelResponse,
)
async def cancel_reservation_delete(
    trip_id: int,
    reservation_id: int,
    passenger: Optional[str] = Query(None),
    payload: Optional[ReservationCreate] = None,
) -> dict[str, Any]:
    """Cancel a reservation via DELETE; the passenger is taken from the query or body."""
    return await _cancel_reservation(trip_id, reservation_id, passenger, payload)


@app.post(
    '/trips/{trip_id}/reservations/{reservation_id}/cancel',
    response_model=CancelResponse,
)
async def cancel_reservation_post(
    trip_id: int,
    reservation_id: int,
    passenger: Optional[str] = Query(None),
    payload: Optional[ReservationCreate] = None,
) -> dict[str, Any]:
    """Cancel a reservation via POST; the passenger is taken from the query or body."""
    return await _cancel_reservation(trip_id, reservation_id, passenger, payload)
