# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_habit_log.py`, the acceptance suite the task owner approved before any code was written (ts11f5c338da9a).
- Run: docker sandbox, `python -m unittest -v test_habit_log.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_accepts_weekday_bounds | passed |
| test_add_rejects_empty_weekdays | passed |
| test_add_rejects_existing_name | passed |
| test_add_rejects_repeated_weekday | passed |
| test_add_rejects_weekday_out_of_range | passed |
| test_add_returns_none | passed |
| test_added_habit_listed | passed |
| test_check_true_then_false | passed |
| test_check_unplanned_day_raises_value_error | passed |
| test_close_returns_none | passed |
| test_habits_sorted | passed |
| test_invalid_dates_rejected | passed |
| test_leap_day_accepted | passed |
| test_longest_chain_skips_unplanned_days | passed |
| test_longest_example | passed |
| test_longest_gap_breaks_run | passed |
| test_longest_over_history | passed |
| test_longest_zero_when_none | passed |
| test_open_creates_empty_log | passed |
| test_rate_end_before_start_raises | passed |
| test_rate_fraction | passed |
| test_rate_none_without_planned_day | passed |
| test_rate_single_day_bounds | passed |
| test_rate_zero_for_missed_days | passed |
| test_reopen_sees_habits_and_marks | passed |
| test_streak_counts_today_when_done | passed |
| test_streak_example | passed |
| test_streak_ignores_marks_after_today | passed |
| test_streak_skips_unmarked_today | passed |
| test_streak_skips_unplanned_days | passed |
| test_streak_zero_without_marks | passed |
| test_uncheck_removes_mark | passed |
| test_unknown_name_raises_key_error | passed |
| test_weekday_bounds_monday_and_sunday | passed |

Run them locally from this folder: `python -m unittest -v test_habit_log.py`.
