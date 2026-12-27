from dataclasses import dataclass, field
from datetime import datetime
from typing import Union

DateInput = Union[datetime, str]


@dataclass
class Shift:
    id: int
    event: str
    start: datetime
    end: datetime
    capacity: int
    volunteers: list[str] = field(default_factory=list)


def _to_datetime(value: DateInput, label: str) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f'{label} is not an ISO datetime: {value!r}') from exc
    raise ValueError(f'{label} must be a datetime or an ISO string')


def _clean_name(volunteer: str) -> str:
    if not isinstance(volunteer, str) or not volunteer.strip():
        raise ValueError('volunteer name must be a non-empty string')
    return volunteer.strip()


def _overlaps(a: Shift, b: Shift) -> bool:
    return a.start < b.end and b.start < a.end


class ShiftBook:
    def __init__(self) -> None:
        self.shifts: dict[int, Shift] = {}
        self._counter: int = 1

    def open_shift(self, event: str, start: DateInput, end: DateInput, capacity: int) -> int:
        if not isinstance(event, str) or not event.strip():
            raise ValueError('event must be a non-empty string')
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError('capacity must be an integer >= 1')
        start_dt = _to_datetime(start, 'start')
        end_dt = _to_datetime(end, 'end')
        if (start_dt.tzinfo is None) != (end_dt.tzinfo is None):
            raise ValueError('start and end must both be timezone-aware or both naive')
        if self.shifts:
            sample = next(iter(self.shifts.values())).start
            if (sample.tzinfo is None) != (start_dt.tzinfo is None):
                raise ValueError('all shifts must use the same timezone convention')
        if end_dt <= start_dt:
            raise ValueError('end must be after start')
        shift_id = self._counter
        self._counter += 1
        self.shifts[shift_id] = Shift(shift_id, event, start_dt, end_dt, capacity)
        return shift_id

    def get(self, shift_id: int) -> Shift:
        try:
            return self.shifts[shift_id]
        except KeyError:
            raise KeyError(f'shift {shift_id} not found') from None

    def sign_up(self, shift_id: int, volunteer: str) -> None:
        shift = self.get(shift_id)
        name = _clean_name(volunteer)
        if name in shift.volunteers:
            raise ValueError(f'{name} is already signed up for shift {shift_id}')
        if len(shift.volunteers) >= shift.capacity:
            raise ValueError(f'shift {shift_id} is full')
        for other in self.shifts.values():
            if other.id != shift.id and name in other.volunteers and _overlaps(shift, other):
                raise ValueError(f'{name} already holds overlapping shift {other.id}')
        shift.volunteers.append(name)

    def withdraw(self, shift_id: int, volunteer: str) -> None:
        shift = self.get(shift_id)
        name = _clean_name(volunteer)
        if name not in shift.volunteers:
            raise KeyError(f'{name} is not signed up for shift {shift_id}')
        shift.volunteers = [v for v in shift.volunteers if v != name]
