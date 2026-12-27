# Route Planner

Pure-Python school bus planner in `route_planner.py`.

## Usage

    plan_routes(students, vehicles, school_start, absent)

- `students`: iterable of `(student_id, travel_minutes)` pairs.
- `vehicles`: iterable of `(vehicle_id, capacity)` pairs.
- `school_start`: `'HH:MM'` string.
- `absent`: set of student ids that will not attend that day (`None` means none).

The result maps each vehicle id to a list of `(stop_no, student_id, 'HH:MM')` tuples.

## Rules

- Absent students are removed before seats are counted.
- Students are assigned farthest first to the first vehicle with a free seat, so no vehicle exceeds its capacity.
- Stops are numbered from 1 in farthest-first order. Ties in travel minutes are broken by ascending student id.
- Pickup time is school start minus the student's own travel minutes, wrapped within a day and written as a zero-padded `HH:MM` string.
- Malformed input, duplicate ids, negative values, and attending students above total capacity raise `ValueError`.
