# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_timetable.py`, the acceptance suite the task owner approved before any code was written (ts7a54db7120e4).
- Run: docker sandbox, `python -m unittest -v test_timetable.py`.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_capacity_equal_to_students_allowed | passed |
| test_capacity_too_small_raises | passed |
| test_duration_crossing_day_raises | passed |
| test_duration_two_start_consecutive_fits | passed |
| test_duration_two_start_only_fits | passed |
| test_idle_multi_hour | passed |
| test_idle_one_gap | passed |
| test_idle_summed_over_students | passed |
| test_idle_zero_adjacent | passed |
| test_idle_zero_different_days | passed |
| test_minimum_idle_chosen | passed |
| test_missing_course_raises_count | passed |
| test_negative_duration_raises | passed |
| test_result_has_every_course | passed |
| test_returns_room_and_start_for_each_course | passed |
| test_room_capacity_picks_big_enough_room | passed |
| test_room_hours_not_counted | passed |
| test_single_room_clash_raises | passed |
| test_student_clash_raises | passed |
| test_student_courses_not_overlapping | passed |
| test_teacher_availability_respected | passed |
| test_teacher_clash_raises | passed |
| test_two_rooms_no_room_clash | passed |
| test_unknown_course_in_enrollments_raises | passed |
| test_unknown_teacher_raises | passed |
| test_zero_duration_raises | passed |

Run them locally from this folder: `python -m unittest -v test_timetable.py`.
