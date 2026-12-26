from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, List, Mapping, Optional, Set, Tuple


@dataclass(frozen=True)
class _Interval:
    start: datetime
    end: datetime


@dataclass(frozen=True)
class _Booking:
    customer: Any
    priority: bool
    employee: str
    start: datetime
    end: datetime


def _to_utc(value: Any, name: str) -> datetime:
    '''Validate that value is a timezone-aware datetime and return it in UTC.

    Raises ValueError if value is not a datetime or has no UTC offset.
    '''
    if not isinstance(value, datetime):
        raise ValueError(f'{name} must be a datetime, got {type(value).__name__}')
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f'{name} must be timezone-aware')
    return value.astimezone(timezone.utc)


def _validate_span(start: Any, end: Any) -> Tuple[datetime, datetime]:
    '''Normalise a start/end pair to UTC and ensure end is later than start.

    Returns the (start, end) tuple in UTC. Raises ValueError on invalid input.
    '''
    s = _to_utc(start, 'start')
    e = _to_utc(end, 'end')
    if e <= s:
        raise ValueError('end must be later than start')
    return s, e


def _to_record(booking: _Booking) -> dict:
    '''Convert an internal booking into the public result dictionary.'''
    return {
        'customer': booking.customer,
        'employee': booking.employee,
        'start': booking.start,
        'end': booking.end,
        'priority': booking.priority,
    }


def _normalise_request(index: int, req: Any) -> Tuple[Any, Any, Any, Any, Any]:
    '''Extract (customer, priority, start, end, employees) from one batch request.

    Accepts a Mapping with keys, a list or tuple in book's positional order
    (customer, priority, start, end[, employees]), or an object exposing the
    attributes customer, start, end (and optionally priority, employees).
    Raises ValueError if the request cannot be read in any of these forms.
    '''
    if isinstance(req, Mapping):
        for key in ('customer', 'start', 'end'):
            if key not in req:
                raise ValueError(f'request {index} is missing {key!r}')
        return (req['customer'], req.get('priority', False), req['start'],
                req['end'], req.get('employees'))
    if isinstance(req, (list, tuple)):
        if len(req) not in (4, 5):
            raise ValueError(f'request {index} must have 4 or 5 items')
        employees = req[4] if len(req) == 5 else None
        return req[0], req[1], req[2], req[3], employees
    if all(hasattr(req, name) for name in ('customer', 'start', 'end')):
        priority = req.priority if hasattr(req, 'priority') else False
        employees = req.employees if hasattr(req, 'employees') else None
        return req.customer, priority, req.start, req.end, employees
    raise ValueError(f'request {index} must be a mapping, a sequence, or an object with customer/start/end')


class Scheduler:
    '''In-memory appointment scheduler with per-employee availability and bookings.'''

    def __init__(self) -> None:
        '''Create an empty scheduler with no availability and no bookings.'''
        self._availability: dict = {}
        self._bookings: dict = {}

    def add_availability(self, employee: str, start: datetime, end: datetime) -> None:
        '''Add a free interval for an employee, merging it with existing intervals.

        Raises ValueError if employee is not a string, if a bound is not a
        timezone-aware datetime, or if end is not later than start.
        '''
        if not isinstance(employee, str):
            raise ValueError('employee must be a string name')
        s, e = _validate_span(start, end)
        intervals: List[_Interval] = list(self._availability.get(employee, []))
        intervals.append(_Interval(s, e))
        intervals.sort(key=lambda iv: iv.start)
        merged: List[_Interval] = []
        for iv in intervals:
            if merged and iv.start <= merged[-1].end:
                last = merged[-1]
                if iv.end > last.end:
                    merged[-1] = _Interval(last.start, iv.end)
            else:
                merged.append(iv)
        self._availability[employee] = merged
        self._bookings.setdefault(employee, [])

    def _candidates(self, employees: Optional[Iterable[str]]) -> List[str]:
        '''Return the known employee names to consider, in order and without duplicates.

        If employees is None, all added employees are returned. Unknown names are dropped.
        '''
        if employees is None:
            return list(self._availability.keys())
        if isinstance(employees, str):
            names = [employees]
        else:
            names = list(employees)
        seen: Set[str] = set()
        result: List[str] = []
        for name in names:
            if name in self._availability and name not in seen:
                seen.add(name)
                result.append(name)
        return result

    def _try_place(self, employee: str, customer: Any, priority: bool,
                   s: datetime, e: datetime) -> Optional[_Booking]:
        '''Book the UTC span [s, e) for employee if it is fully free.

        Returns the new booking, or None if the span is not inside an availability
        interval or overlaps an existing booking of that employee.
        '''
        inside = any(iv.start <= s and e <= iv.end
                     for iv in self._availability.get(employee, []))
        if not inside:
            return None
        for existing in self._bookings.get(employee, []):
            if existing.start < e and s < existing.end:
                return None
        booking = _Booking(customer, priority, employee, s, e)
        self._bookings.setdefault(employee, []).append(booking)
        return booking

    def book(self, customer: Any, priority: bool, start: datetime, end: datetime,
             employees: Optional[Iterable[str]] = None) -> Optional[dict]:
        '''Book one appointment for the first eligible free employee.

        Returns a record dict with customer, employee, start, end (UTC), or None
        if no candidate employee has the whole span free. Raises ValueError on
        invalid datetimes or when end is not later than start.
        '''
        s, e = _validate_span(start, end)
        is_priority = bool(priority)
        for name in self._candidates(employees):
            booking = self._try_place(name, customer, is_priority, s, e)
            if booking is not None:
                return _to_record(booking)
        return None

    def book_many(self, requests: Iterable[Any]) -> List[Optional[dict]]:
        '''Book a batch of requests together, serving priority requests first.

        Each request may be a Mapping, a sequence in book's positional order
        (customer, priority, start, end[, employees]), or an object with those
        attributes. Priority requests are placed before regular ones; ties keep
        input order. Existing bookings are never removed. Returns one result per
        request in input order, with None for requests that could not be booked.
        Raises ValueError for unreadable requests or invalid datetimes.
        '''
        prepared: List[Tuple[int, Any, bool, datetime, datetime, List[str]]] = []
        for index, req in enumerate(requests):
            customer, priority, start, end, employees = _normalise_request(index, req)
            s, e = _validate_span(start, end)
            candidates = self._candidates(employees)
            prepared.append((index, customer, bool(priority), s, e, candidates))

        order = sorted(prepared, key=lambda item: (not item[2], item[0]))
        results: List[Optional[dict]] = [None] * len(prepared)
        for index, customer, is_priority, s, e, candidates in order:
            result: Optional[dict] = None
            for name in candidates:
                booking = self._try_place(name, customer, is_priority, s, e)
                if booking is not None:
                    result = _to_record(booking)
                    break
            results[index] = result
        return results

    def cancel(self, employee: str, start: datetime, end: datetime) -> None:
        '''Cancel the booking of employee with exactly this span, freeing it for new bookings.

        start and end are compared as UTC instants. Only the matching booking is
        removed; availability intervals are unchanged. If nothing matches, the
        call does nothing. Raises ValueError for naive datetimes or when end is
        not later than start.
        '''
        s, e = _validate_span(start, end)
        current = self._bookings.get(employee, [])
        kept = [b for b in current if not (b.start == s and b.end == e)]
        if len(kept) != len(current):
            self._bookings[employee] = kept
        return None
