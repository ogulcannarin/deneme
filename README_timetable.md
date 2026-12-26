# University Timetable Builder

This module builds a conflict-free university timetable and minimises the idle hours in student timetables.

## Public API

### build_schedule(courses, enrollments, teacher_availability, rooms, slots)

- `courses`: `{course_id: (duration_in_hours, teacher)}`
- `enrollments`: `{student_id: [course_id, ...]}`
- `teacher_availability`: `{teacher: [(day, hour), ...]}`
- `rooms`: `{room_id: capacity}`
- `slots`: list of `(day, hour)` pairs forming the timetable grid

Returns `{course_id: (room_id, (day, hour))}`. Each course occupies consecutive hours on one day, all inside the teacher availability and the slot grid. The result has no teacher, room or student clashes, and room capacity is never exceeded. Among all conflict-free timetables, the one with the fewest student idle hours is returned.

Raises `ValueError('no conflict-free timetable exists')` when no complete conflict-free timetable exists. Raises `ValueError` for malformed input, such as non-positive durations, unknown teachers, or enrolled courses that are not in `courses`.

### count_idle_hours(schedule, enrollments, courses)

Counts, for every student and every day, the free hours strictly between the first and last class of that student. The counts are summed over all students. Unused classroom hours and days with a single class are not counted.

Raises `ValueError` when an enrolled course is missing from `schedule`.

## Notes

- Idle hours are measured only in student timetables.
- Equal-score timetables are resolved deterministically by input order.
