# Dormitory room placement

In-memory module `dorm_placement.py` for placing students into dormitory rooms.

## Rules

- Smoking status and sleep habit are hard rules: a room holds only students who share both with every occupant. An empty room accepts any student.
- Room capacity is never exceeded.
- Preference labels only rank candidate rooms (most shared labels first, ties by room registration order). They never block placement.
- Students who cannot be placed wait in a first-come, first-served list. A freed seat goes to the earliest waiting compatible student.
- Room changes are immediate: granted when the target room is compatible and has a free seat, otherwise refused without a pending request. The seat freed by a granted change is offered to the waiting list first.

## Main API

- `Dormitory.add_room(room_id, capacity, labels=None)`
- `Dormitory.request_placement(student)` returns the room id or `None` when waiting.
- `Dormitory.room_of(student_id)` returns the room id, `None` when waiting, or raises `KeyError`.
- `Dormitory.remove_student(student_id)` returns the id of the student who entered the freed seat, or `None`.
- `Dormitory.request_room_change(student_id, target_room_id)` returns `True` when granted, `False` when refused.

## Errors

- `ValueError`: invalid capacity, duplicate room, duplicate student, waiting student asking for a room change.
- `KeyError`: unknown student or room.
