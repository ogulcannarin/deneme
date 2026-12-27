"""School bus stop planning: assigns students to vehicles and computes pickup times."""

from typing import Any, Iterable, Optional

MINUTES_PER_DAY = 1440

StudentRecord = tuple[str, int]
VehicleRecord = tuple[str, int]
StopRecord = tuple[int, str, str]


def _parse_school_start(value: Any) -> int:
    if not isinstance(value, str):
        raise ValueError('school_start must be an HH:MM string')
    parts = value.split(':')
    if len(parts) != 2:
        raise ValueError('school_start must be in HH:MM format, got ' + repr(value))
    for part in parts:
        if len(part) != 2 or not part.isascii() or not part.isdigit():
            raise ValueError('school_start must be in HH:MM format, got ' + repr(value))
    hour = int(parts[0])
    minute = int(parts[1])
    if hour > 23 or minute > 59:
        raise ValueError('school_start out of range: ' + repr(value))
    return hour * 60 + minute


def _non_negative_int(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(label + ' must be an integer, got ' + repr(value))
    if value < 0:
        raise ValueError(label + ' must not be negative, got ' + repr(value))
    return value


def _normalise_students(students: Any) -> list[StudentRecord]:
    try:
        items = list(students)
    except TypeError as exc:
        raise ValueError('students must be an iterable of (id, minutes) pairs') from exc
    result: list[StudentRecord] = []
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError('each student must be an (id, minutes) pair')
        student_id, minutes = item
        if not isinstance(student_id, str) or not student_id:
            raise ValueError('student id must be a non-empty string')
        if student_id in seen:
            raise ValueError('duplicate student id: ' + repr(student_id))
        seen.add(student_id)
        result.append((student_id, _non_negative_int(minutes, 'travel minutes')))
    return result


def _normalise_vehicles(vehicles: Any) -> list[VehicleRecord]:
    try:
        items = list(vehicles)
    except TypeError as exc:
        raise ValueError('vehicles must be an iterable of (id, capacity) pairs') from exc
    result: list[VehicleRecord] = []
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError('each vehicle must be an (id, capacity) pair')
        vehicle_id, capacity = item
        if not isinstance(vehicle_id, str) or not vehicle_id:
            raise ValueError('vehicle id must be a non-empty string')
        if vehicle_id in seen:
            raise ValueError('duplicate vehicle id: ' + repr(vehicle_id))
        seen.add(vehicle_id)
        result.append((vehicle_id, _non_negative_int(capacity, 'vehicle capacity')))
    return result


def _normalise_absent(absent: Optional[Iterable[Any]]) -> set[str]:
    if absent is None:
        return set()
    if isinstance(absent, (str, bytes)):
        raise ValueError('absent must be a collection of student ids, not a string')
    try:
        items = list(absent)
    except TypeError as exc:
        raise ValueError('absent must be an iterable of student ids') from exc
    for item in items:
        if not isinstance(item, str):
            raise ValueError('absent student ids must be strings')
    return set(items)


def _format_clock(minutes_since_midnight: int) -> str:
    wrapped = minutes_since_midnight % MINUTES_PER_DAY
    hour, minute = divmod(wrapped, 60)
    return '{:02d}:{:02d}'.format(hour, minute)


def plan_routes(
    students: Iterable[tuple[str, int]],
    vehicles: Iterable[tuple[str, int]],
    school_start: str,
    absent: Optional[Iterable[str]],
) -> dict[str, list[StopRecord]]:
    """Plan vehicle routes.

    Students are (id, travel_minutes) pairs, vehicles are (id, capacity) pairs,
    school_start is an 'HH:MM' string and absent is a collection of student ids
    that will not attend today. Absent students are removed before seats are
    counted. Students are assigned farthest first to the first vehicle with a
    free seat. Ties in travel minutes are broken by ascending student id.
    Each vehicle's stops are numbered from 1 in farthest-first order, and each
    pickup time is school start minus the student's own travel minutes.

    Returns a dict keyed by vehicle id; each value is a list of
    (stop_no, student_id, 'HH:MM') tuples. Raises ValueError for malformed input
    or when the attending students exceed the total vehicle capacity.
    """
    student_list = _normalise_students(students)
    vehicle_list = _normalise_vehicles(vehicles)
    school_minutes = _parse_school_start(school_start)
    absent_ids = _normalise_absent(absent)

    attending = [record for record in student_list if record[0] not in absent_ids]
    total_capacity = sum(capacity for _, capacity in vehicle_list)
    if len(attending) > total_capacity:
        raise ValueError(
            'attending students (' + str(len(attending))
            + ') exceed total vehicle capacity (' + str(total_capacity) + ')'
        )

    ordered = sorted(attending, key=lambda record: (-record[1], record[0]))

    slots: list[list[Any]] = [[vehicle_id, capacity, []] for vehicle_id, capacity in vehicle_list]
    for student_id, minutes in ordered:
        placed = False
        for slot in slots:
            if len(slot[2]) < slot[1]:
                slot[2].append((student_id, minutes))
                placed = True
                break
        if not placed:
            raise ValueError('no vehicle seat available for student ' + repr(student_id))

    result: dict[str, list[StopRecord]] = {}
    for vehicle_id, _capacity, assigned in slots:
        stops: list[StopRecord] = []
        for stop_no, (student_id, minutes) in enumerate(assigned, start=1):
            pickup = _format_clock(school_minutes - minutes)
            stops.append((stop_no, student_id, pickup))
        result[vehicle_id] = stops
    return result
