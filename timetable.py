'''Conflict-free university timetable construction with idle-hour minimisation.

Courses are placed as (room, (day, hour)) pairs. A placement is valid only when
the teacher, the room and every enrolled student are free for all hours of the
course, the room capacity covers the enrolment, and the hours lie inside both
the teacher availability and the caller-supplied slot grid. Among all complete
valid timetables, the one with the fewest idle hours in student timetables is
returned; ties are resolved deterministically by input order.
'''

from collections.abc import Iterable, Mapping
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple

NO_TIMETABLE_MESSAGE = 'no conflict-free timetable exists'

Slot = Tuple[Any, int]


def _check_hashable(value: Any, what: str) -> None:
    try:
        hash(value)
    except TypeError as exc:
        raise ValueError(f'{what} must be hashable: {value!r}') from exc


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _normalize_slot(raw: Any) -> Slot:
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        raise ValueError(f'slot must be a (day, hour) pair: {raw!r}')
    day, hour = raw[0], raw[1]
    _check_hashable(day, 'day')
    if not _is_int(hour):
        raise ValueError(f'hour must be an integer: {raw!r}')
    return (day, hour)


def _normalize_courses(courses: Any) -> Dict[Any, Tuple[int, Any]]:
    if not isinstance(courses, Mapping):
        raise ValueError('courses must be a mapping of course_id to (duration, teacher)')
    result: Dict[Any, Tuple[int, Any]] = {}
    for cid, value in courses.items():
        _check_hashable(cid, 'course id')
        if not isinstance(value, (tuple, list)) or len(value) != 2:
            raise ValueError(f'course {cid!r} must be a (duration, teacher) pair')
        duration, teacher = value[0], value[1]
        if not _is_int(duration) or duration <= 0:
            raise ValueError(f'duration of course {cid!r} must be a positive integer')
        _check_hashable(teacher, 'teacher')
        result[cid] = (duration, teacher)
    return result


def _normalize_enrollments(enrollments: Any, course_map: Dict[Any, Tuple[int, Any]]) -> Dict[Any, List[Any]]:
    if not isinstance(enrollments, Mapping):
        raise ValueError('enrollments must be a mapping of student_id to a list of course ids')
    result: Dict[Any, List[Any]] = {}
    for student, raw in enrollments.items():
        _check_hashable(student, 'student id')
        if isinstance(raw, str):
            items: List[Any] = [raw]
        elif isinstance(raw, Iterable):
            items = list(raw)
        else:
            raise ValueError(f'enrollments of student {student!r} must be a list of course ids')
        chosen: List[Any] = []
        for cid in items:
            _check_hashable(cid, 'course id')
            if cid not in course_map:
                raise ValueError(f'student {student!r} is enrolled in unknown course {cid!r}')
            if cid not in chosen:
                chosen.append(cid)
        result[student] = chosen
    return result


def _normalize_availability(raw: Any) -> Dict[Any, Set[Slot]]:
    if not isinstance(raw, Mapping):
        raise ValueError('teacher_availability must be a mapping of teacher to (day, hour) pairs')
    result: Dict[Any, Set[Slot]] = {}
    for teacher, slots_raw in raw.items():
        _check_hashable(teacher, 'teacher')
        if isinstance(slots_raw, str) or not isinstance(slots_raw, Iterable):
            raise ValueError(f'availability of teacher {teacher!r} must be a list of (day, hour) pairs')
        result[teacher] = {_normalize_slot(item) for item in slots_raw}
    return result


def _normalize_rooms(raw: Any) -> Dict[Any, int]:
    if not isinstance(raw, Mapping):
        raise ValueError('rooms must be a mapping of room_id to capacity')
    result: Dict[Any, int] = {}
    for room, capacity in raw.items():
        _check_hashable(room, 'room id')
        if not _is_int(capacity) or capacity < 0:
            raise ValueError(f'capacity of room {room!r} must be a non-negative integer')
        result[room] = capacity
    return result


def _normalize_slots(raw: Any) -> List[Slot]:
    if isinstance(raw, str) or not isinstance(raw, Iterable):
        raise ValueError('slots must be an iterable of (day, hour) pairs')
    result: List[Slot] = []
    seen: Set[Slot] = set()
    for item in raw:
        slot = _normalize_slot(item)
        if slot not in seen:
            seen.add(slot)
            result.append(slot)
    return result


def _idle_total(student_courses: Dict[Any, List[Any]], starts: Dict[Any, Slot], durations: Dict[Any, int]) -> int:
    total = 0
    for cids in student_courses.values():
        by_day: Dict[Any, Set[int]] = {}
        for cid in cids:
            day, hour = starts[cid]
            by_day.setdefault(day, set()).update(range(hour, hour + durations[cid]))
        for hours in by_day.values():
            total += max(hours) - min(hours) + 1 - len(hours)
    return total


def build_schedule(
    courses: Any,
    enrollments: Any,
    teacher_availability: Any,
    rooms: Any,
    slots: Any,
) -> Dict[Any, Tuple[Any, Slot]]:
    '''Return {course_id: (room, (day, hour))} with the minimum total student idle hours.

    Raises ValueError for malformed inputs and when no conflict-free timetable exists.
    '''
    course_map = _normalize_courses(courses)
    student_courses = _normalize_enrollments(enrollments, course_map)
    availability = _normalize_availability(teacher_availability)
    capacities = _normalize_rooms(rooms)
    slot_list = _normalize_slots(slots)
    slot_set = set(slot_list)

    for cid, (_, teacher) in course_map.items():
        if teacher not in availability:
            raise ValueError(f'teacher {teacher!r} of course {cid!r} is not in teacher_availability')

    course_ids = list(course_map)
    if not course_ids:
        return {}

    students_of: Dict[Any, List[Any]] = {cid: [] for cid in course_ids}
    for student, cids in student_courses.items():
        for cid in cids:
            students_of[cid].append(student)

    durations: Dict[Any, int] = {cid: course_map[cid][0] for cid in course_ids}

    options: Dict[Any, List[Tuple[Any, Slot, FrozenSet[Tuple]]]] = {}
    for cid in course_ids:
        duration, teacher = course_map[cid]
        students = students_of[cid]
        fitting_rooms = [room for room, cap in capacities.items() if cap >= len(students)]
        free_hours = availability[teacher]
        course_options: List[Tuple[Any, Slot, FrozenSet[Tuple]]] = []
        for day, hour in slot_list:
            block = [(day, hour + k) for k in range(duration)]
            if not all(cell in slot_set and cell in free_hours for cell in block):
                continue
            for room in fitting_rooms:
                cells: Set[Tuple] = set()
                for cell_day, cell_hour in block:
                    cells.add(('T', teacher, cell_day, cell_hour))
                    cells.add(('R', room, cell_day, cell_hour))
                    for student in students:
                        cells.add(('S', student, cell_day, cell_hour))
                course_options.append((room, (day, hour), frozenset(cells)))
        options[cid] = course_options

    occupied: Set[Tuple] = set()
    assignment: Dict[Any, Tuple[Any, Slot]] = {}
    best_assignment: Optional[Dict[Any, Tuple[Any, Slot]]] = None
    best_score: Optional[int] = None

    def search(remaining: List[Any]) -> None:
        nonlocal best_assignment, best_score
        if best_score == 0:
            return
        if not remaining:
            starts = {cid: placement[1] for cid, placement in assignment.items()}
            score = _idle_total(student_courses, starts, durations)
            if best_score is None or score < best_score:
                best_score = score
                best_assignment = dict(assignment)
            return
        chosen: Any = None
        chosen_opts: Optional[List[Tuple[Any, Slot, FrozenSet[Tuple]]]] = None
        for cid in remaining:
            feasible = [opt for opt in options[cid] if opt[2].isdisjoint(occupied)]
            if not feasible:
                return
            if chosen_opts is None or len(feasible) < len(chosen_opts):
                chosen = cid
                chosen_opts = feasible
        if chosen_opts is None:
            return
        rest = [cid for cid in remaining if cid != chosen]
        for room, slot, cells in chosen_opts:
            occupied.update(cells)
            assignment[chosen] = (room, slot)
            search(rest)
            occupied.difference_update(cells)
            del assignment[chosen]
            if best_score == 0:
                return

    search(course_ids)

    if best_assignment is None:
        raise ValueError(NO_TIMETABLE_MESSAGE)
    return {cid: best_assignment[cid] for cid in course_ids}


def count_idle_hours(schedule: Any, enrollments: Any, courses: Any) -> int:
    '''Sum, over all students and days, the free hours strictly between their first and last class.'''
    course_map = _normalize_courses(courses)
    student_courses = _normalize_enrollments(enrollments, course_map)
    if not isinstance(schedule, Mapping):
        raise ValueError('schedule must be a mapping of course_id to (room, (day, hour))')

    starts: Dict[Any, Slot] = {}
    for cid, value in schedule.items():
        _check_hashable(cid, 'course id')
        if not isinstance(value, (tuple, list)) or len(value) != 2:
            raise ValueError(f'schedule entry of course {cid!r} must be (room, (day, hour))')
        starts[cid] = _normalize_slot(value[1])

    for student, cids in student_courses.items():
        for cid in cids:
            if cid not in starts:
                raise ValueError(f'enrolled course {cid!r} of student {student!r} is missing from the schedule')

    durations: Dict[Any, int] = {cid: dur for cid, (dur, _) in course_map.items()}
    return _idle_total(student_courses, starts, durations)
