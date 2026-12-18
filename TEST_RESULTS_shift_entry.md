# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_shift_entry.py`, the acceptance suite the task owner approved before any code was written (ts453a0e816fe3).
- Run: docker sandbox, `python -m unittest -v test_shift_entry.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_boundary_times_accepted | passed |
| test_containment_rejected_in_either_order | passed |
| test_daily_excess_is_overtime | passed |
| test_day_shift_minutes_no_night | passed |
| test_empty_week | passed |
| test_empty_worker_rejected | passed |
| test_end_at_midnight_is_next_day | passed |
| test_example_minutes_and_night | passed |
| test_example_span | passed |
| test_example_summary | passed |
| test_malformed_times_rejected | passed |
| test_negative_day_rejected_zero_accepted | passed |
| test_night_window_edges | passed |
| test_night_window_partial | passed |
| test_other_day_no_conflict | passed |
| test_other_worker_no_conflict | passed |
| test_overlap_rejected | passed |
| test_overnight_belongs_to_its_day | passed |
| test_overnight_minutes_plain | passed |
| test_overnight_overlap_rejected | passed |
| test_overtime_day_pay | passed |
| test_pay_rounds_down_below_half | passed |
| test_pay_rounds_half_up | passed |
| test_pay_uses_worker_rate | passed |
| test_regular_day_pay | passed |
| test_same_day_shifts_summed | passed |
| test_span_day_shift | passed |
| test_span_overnight_ends_next_day | passed |
| test_start_equal_end_rejected | passed |
| test_summary_keys | passed |
| test_summary_no_shifts_zeros | passed |
| test_summary_unknown_worker_keyerror | passed |
| test_touching_across_midnight_allowed | passed |
| test_touching_endpoints_allowed | passed |
| test_under_daily_limit | passed |
| test_unknown_worker_add_keyerror | passed |
| test_week_of_floor_by_seven | passed |
| test_weekly_2401_moves_one_minute | passed |
| test_weekly_cap_in_summary | passed |
| test_weekly_excess_moved_to_overtime | passed |
| test_weekly_normal_exactly_2400_no_overtime | passed |
| test_weeks_split_separately | passed |

Run them locally from this folder: `python -m unittest -v test_shift_entry.py`.
