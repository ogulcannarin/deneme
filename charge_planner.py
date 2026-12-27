# Power-limited EV charging planner with night-tariff shifting and pricing.
from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from fractions import Fraction
from typing import Any, Dict, Iterator, List, NamedTuple, Sequence, Tuple

DAY_MINUTES = 1440
_CLOCK_RE = re.compile(r'^(\d{1,2}):(\d{2})$')
_BASE_DATE = datetime(2000, 1, 1)


class Slot(NamedTuple):
    # Start instant of the slot and the constant charging power during it.
    start: datetime
    power_kw: float


def _to_fraction(value: Any, name: str) -> Fraction:
    """Convert a real number (int, float or Fraction) to an exact Fraction.

    Raises TypeError for non-numeric values (including bool) and ValueError
    for non-finite floats. Floats are converted via their repr to avoid
    binary rounding noise.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        raise TypeError(f'{name} must be a real number, got {type(value).__name__}')
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f'{name} must be finite')
        return Fraction(repr(value))
    return Fraction(value)


def _positive_fraction(value: Any, name: str) -> Fraction:
    """Return value as a Fraction, requiring it to be strictly positive."""
    result = _to_fraction(value, name)
    if result <= 0:
        raise ValueError(f'{name} must be positive')
    return result


def _non_negative_fraction(value: Any, name: str) -> Fraction:
    """Return value as a Fraction, requiring it to be zero or greater."""
    result = _to_fraction(value, name)
    if result < 0:
        raise ValueError(f'{name} must not be negative')
    return result


def _check_vehicle_id(value: Any) -> str:
    """Validate that a vehicle_id is a non-empty string and return it."""
    if not isinstance(value, str):
        raise TypeError('vehicle_id must be a string')
    if not value.strip():
        raise ValueError('vehicle_id must not be empty')
    return value


def _check_slot_minutes(value: Any) -> int:
    """Validate that slot_minutes is a positive integer and return it."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError('slot_minutes must be an integer')
    if value <= 0:
        raise ValueError('slot_minutes must be positive')
    return value


def _parse_moment(value: Any, name: str) -> Tuple[datetime, bool]:
    """Parse an 'HH:MM' string, ISO datetime string or datetime into a naive datetime.

    Returns (moment, is_time_only). Time-only values are anchored to a base date.
    Timezone-aware values are rejected.
    """
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            raise ValueError(f'{name} must be timezone-naive')
        return value, False
    if not isinstance(value, str):
        raise TypeError(f'{name} must be an HH:MM string or a datetime, got {type(value).__name__}')
    text = value.strip()
    match = _CLOCK_RE.match(text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        if hour > 23 or minute > 59:
            raise ValueError(f'{name} has an out-of-range time: {value!r}')
        return datetime(_BASE_DATE.year, _BASE_DATE.month, _BASE_DATE.day, hour, minute), True
    try:
        moment = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f'{name} is malformed: {value!r}') from exc
    if moment.tzinfo is not None:
        raise ValueError(f'{name} must be timezone-naive')
    return moment, False


def _validate_night_hours(night_hours: Any) -> Tuple[int, int]:
    """Validate a (start_hour, end_hour) night window with hours in 0..23.

    Returns the pair unchanged. Equal start and end are rejected.
    """
    try:
        start_hour, end_hour = night_hours
    except (TypeError, ValueError) as exc:
        raise ValueError('night_hours must be a (start_hour, end_hour) pair') from exc
    for hour in (start_hour, end_hour):
        if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
            raise ValueError('night_hours values must be integers within 0..23')
    if start_hour == end_hour:
        raise ValueError('night_hours window must not be empty or cover the whole day')
    return start_hour, end_hour


def _is_night(hour: int, window: Tuple[int, int]) -> bool:
    """Return True if an hour falls in the night window.

    The window is [start, end). Windows that wrap midnight (start > end)
    cover hours >= start or < end.
    """
    start_hour, end_hour = window
    if start_hour < end_hour:
        return start_hour <= hour < end_hour
    return hour >= start_hour or hour < end_hour


def _slot_start_hour(start: Any) -> int:
    """Return the start hour (0..23) of a slot start given as an hour, HH:MM, time or datetime."""
    if isinstance(start, (datetime, time)):
        return start.hour
    if isinstance(start, str):
        moment, _ = _parse_moment(start, 'slot start')
        return moment.hour
    if isinstance(start, bool) or not isinstance(start, int):
        raise TypeError('slot start must be an hour, an HH:MM string, a time or a datetime')
    if not 0 <= start <= 23:
        raise ValueError('slot start hour must be within 0..23')
    return start


def _read_slot(slot: Any) -> Tuple[Any, Any]:
    """Extract (start, power_kw) from a Slot, a mapping, an object or a 2-item pair."""
    # Supports Slot/attribute objects, mappings with start and power_kw (or power), and (start, power) pairs.
    if isinstance(slot, Mapping):
        return slot.get('start'), slot.get('power_kw', slot.get('power'))
    if hasattr(slot, 'start') and hasattr(slot, 'power_kw'):
        return slot.start, slot.power_kw
    if isinstance(slot, (tuple, list)) and len(slot) == 2:
        return slot[0], slot[1]
    raise TypeError('unsupported slot shape; expected (start, power_kw) pair or Slot')


@dataclass
class ChargeRequest:
    """A charging request: energy to deliver, departure time and the vehicle's charging power."""

    vehicle_id: str
    energy_kwh: float
    departure_time: Any
    power_kw: float

    def __post_init__(self) -> None:
        """Validate the request fields; raise TypeError or ValueError on bad input."""
        _check_vehicle_id(self.vehicle_id)
        _positive_fraction(self.energy_kwh, 'energy_kwh')
        _positive_fraction(self.power_kw, 'power_kw')
        _parse_moment(self.departure_time, 'departure_time')


@dataclass
class ScheduleEntry:
    """The planned charging slots of one vehicle, all of length slot_minutes."""

    vehicle_id: str
    slot_minutes: int
    slots: List[Any]

    def __post_init__(self) -> None:
        """Validate vehicle_id and slot_minutes and copy slots into a list."""
        _check_vehicle_id(self.vehicle_id)
        _check_slot_minutes(self.slot_minutes)
        self.slots = list(self.slots)


@dataclass
class ChargePlan:
    # entries is a plain list of ScheduleEntry objects, in planning order;
    # unscheduled lists ids that could not be fully delivered before departure.
    entries: List[ScheduleEntry] = field(default_factory=list)
    unscheduled: List[str] = field(default_factory=list)


def _resolve_departure(request: ChargeRequest, start: datetime) -> datetime:
    """Turn a request's departure_time into an absolute datetime after start.

    Time-only departures use the start date, moving to the next day if they
    are not after start. Full datetimes must be strictly after start.
    """
    moment, is_time_only = _parse_moment(request.departure_time, 'departure_time')
    if is_time_only:
        moment = datetime.combine(start.date(), moment.time())
        if moment <= start:
            moment += timedelta(days=1)
    elif moment <= start:
        raise ValueError(f'departure_time of {request.vehicle_id!r} must be after start_time')
    return moment


def plan_charging(
    requests: Sequence[ChargeRequest],
    power_limit_kw: float,
    start_time: Any,
    slot_minutes: int,
    night_hours: Tuple[int, int],
) -> ChargePlan:
    """Plan charging for requests under a station-wide power limit.

    Requests are ordered by departure (earliest first, ties by input order).
    Each request uses only slots that end at or before its departure, filling
    night-window slots before day slots, and never exceeding the per-slot
    power limit. A request that cannot be fully delivered is listed in
    plan.unscheduled and nothing is committed for it.
    """
    limit = _positive_fraction(power_limit_kw, 'power_limit_kw')
    slot_len = _check_slot_minutes(slot_minutes)
    if DAY_MINUTES % slot_len != 0:
        raise ValueError('slot_minutes must divide 1440 (one day)')
    window = _validate_night_hours(night_hours)
    start, _ = _parse_moment(start_time, 'start_time')

    pending: List[Tuple[datetime, int, ChargeRequest]] = []
    seen: set = set()
    for index, request in enumerate(requests):
        if not isinstance(request, ChargeRequest):
            raise TypeError('requests must contain ChargeRequest objects')
        if request.vehicle_id in seen:
            raise ValueError(f'duplicate vehicle_id {request.vehicle_id!r}')
        seen.add(request.vehicle_id)
        pending.append((_resolve_departure(request, start), index, request))
    # Earliest departure first; ties keep the input order (deterministic).
    pending.sort(key=lambda item: (item[0], item[1]))

    slot_span = timedelta(minutes=slot_len)
    slot_hours = Fraction(slot_len, 60)
    used: Dict[int, Fraction] = {}
    plan = ChargePlan()

    for departure, _, request in pending:
        power = _to_fraction(request.power_kw, 'power_kw')
        remaining = _to_fraction(request.energy_kwh, 'energy_kwh')
        # Only slots that end at or before departure are usable.
        span = (departure - start) // slot_span
        # Night-window slots first, then day slots; earliest first inside each group.
        order = sorted(
            range(span),
            key=lambda k: (not _is_night((start + k * slot_span).hour, window), k),
        )
        chosen: List[Tuple[int, Fraction]] = []
        for k in order:
            if remaining <= 0:
                break
            free = limit - used.get(k, Fraction(0))
            if free <= 0:
                continue
            rate = min(power, free, remaining / slot_hours)
            chosen.append((k, rate))
            remaining -= rate * slot_hours

        if remaining > 0:
            # Not fully deliverable: nothing is committed for this vehicle.
            plan.unscheduled.append(request.vehicle_id)
            continue

        slots: List[Slot] = []
        for k, rate in sorted(chosen):
            used[k] = used.get(k, Fraction(0)) + rate
            slots.append(Slot(start + k * slot_span, float(rate)))
        plan.entries.append(ScheduleEntry(request.vehicle_id, slot_len, slots))
    return plan


def charging_cost(
    entries: Any,
    night_hours: Tuple[int, int],
    night_price: float,
    day_price: float,
) -> Dict[str, float]:
    """Price each vehicle's scheduled energy at night or day rates.

    entries may be a ChargePlan, a mapping of ScheduleEntry objects or any
    iterable of ScheduleEntry objects. Each slot's energy is
    power_kw * slot_minutes / 60, priced by the slot's start hour against
    night_hours. Returns a dict keyed by vehicle_id.
    """
    window = _validate_night_hours(night_hours)
    night_rate = _non_negative_fraction(night_price, 'night_price')
    day_rate = _non_negative_fraction(day_price, 'day_price')

    if isinstance(entries, ChargePlan):
        items = list(entries.entries)
    elif isinstance(entries, Mapping):
        items = list(entries.values())
    else:
        items = list(entries)

    result: Dict[str, float] = {}
    for entry in items:
        if not (hasattr(entry, 'vehicle_id') and hasattr(entry, 'slot_minutes') and hasattr(entry, 'slots')):
            raise TypeError('entries must contain ScheduleEntry objects')
        vehicle_id = _check_vehicle_id(entry.vehicle_id)
        slot_hours = Fraction(_check_slot_minutes(entry.slot_minutes), 60)
        if vehicle_id in result:
            raise ValueError(f'duplicate vehicle_id {vehicle_id!r} in entries')
        total = Fraction(0)
        for raw in entry.slots:
            start_raw, power_raw = _read_slot(raw)
            hour = _slot_start_hour(start_raw)
            power = _non_negative_fraction(power_raw, 'power_kw')
            energy = power * slot_hours
            rate = night_rate if _is_night(hour, window) else day_rate
            total += energy * rate
        result[vehicle_id] = float(total)
    return result
