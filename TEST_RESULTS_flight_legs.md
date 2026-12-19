# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_flight_legs.py`, the acceptance suite the task owner approved before any code was written (ts2387cedb3e14).
- Run: docker sandbox, `python -m unittest -v test_flight_legs.py`.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_number_raises | passed |
| test_add_then_departures_contains_leg | passed |
| test_arrive_before_depart_rejected | passed |
| test_arrive_equal_depart_rejected | passed |
| test_arrive_one_minute_after_accepted | passed |
| test_cancel_returns_leg_and_removes | passed |
| test_cancel_unknown_raises | passed |
| test_cancelled_leg_not_used | passed |
| test_chain_requires_consecutive_airports | passed |
| test_clock_day_one_suffix | passed |
| test_clock_day_two_suffix | passed |
| test_clock_day_zero_format | passed |
| test_connection_exactly_min_accepted | passed |
| test_connection_one_less_rejected | passed |
| test_depart_zero_accepted | passed |
| test_departures_after_default_includes_zero | passed |
| test_departures_after_inclusive_edge | passed |
| test_departures_airport_is_case_sensitive | passed |
| test_departures_filters_by_origin | passed |
| test_departures_sorted_by_depart_then_number | passed |
| test_describe_empty_trip | passed |
| test_describe_joins_lines_with_newline | passed |
| test_describe_next_day_suffix | passed |
| test_describe_single_leg_line | passed |
| test_describe_wait_line | passed |
| test_direct_flight_found | passed |
| test_earlier_arrival_beats_fewer_legs | passed |
| test_earliest_arrival_wins | passed |
| test_fewer_legs_on_equal_arrival | passed |
| test_find_trip_leaves_board_unchanged | passed |
| test_first_leg_must_depart_at_or_after_ready_at | passed |
| test_later_first_departure_on_tie | passed |
| test_leg_fields_in_order | passed |
| test_leg_is_frozen | passed |
| test_min_connection_zero_same_minute | passed |
| test_negative_depart_rejected | passed |
| test_no_trip_returns_none | passed |
| test_origin_equals_dest_returns_empty | passed |
| test_same_origin_dest_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_flight_legs.py`.
