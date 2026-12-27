# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_route_planner.py`, the acceptance suite the task owner approved before any code was written (ts08601971b35d).
- Run: docker sandbox, `python -m unittest -v test_route_planner.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_absent_student_appears_nowhere | passed |
| test_absent_students_do_not_use_capacity | passed |
| test_each_present_student_assigned_exactly_once | passed |
| test_empty_absent_set_keeps_everyone | passed |
| test_no_vehicle_exceeds_its_capacity | passed |
| test_overflow_raises_value_error | passed |
| test_pickup_crosses_hour_boundary | passed |
| test_pickup_is_school_start_minus_own_travel | passed |
| test_pickup_time_format_is_hhmm_with_leading_zero | passed |
| test_pickup_uses_own_stop_not_route_offset | passed |
| test_result_has_vehicle_id_keys | passed |
| test_single_vehicle_at_exact_capacity_is_accepted | passed |
| test_stop_entry_is_order_id_and_time | passed |
| test_stop_numbers_start_at_one_and_increase | passed |
| test_stops_ordered_farthest_first | passed |
| test_total_capacity_exactly_met_is_accepted | passed |
| test_zero_travel_pickup_equals_school_start | passed |

Run them locally from this folder: `python -m unittest -v test_route_planner.py`.
