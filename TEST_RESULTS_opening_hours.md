# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_opening_hours.py`, the acceptance suite the task owner approved before any code was written (tsbcdf97e15d12).
- Run: docker sandbox, `python -m unittest -v test_opening_hours.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_before_opening_is_closed | passed |
| test_closing_time_is_exclusive | passed |
| test_day_range_covers_every_day_from_first_to_last | passed |
| test_midnight_start_boundary | passed |
| test_opening_time_is_inclusive | passed |
| test_overnight_day_range | passed |
| test_overnight_does_not_open_early_on_its_own_day | passed |
| test_overnight_evening_part_is_open_same_day | passed |
| test_overnight_part_after_midnight_is_open_next_day | passed |
| test_overnight_wraps_from_sunday_to_monday | passed |
| test_returns_boolean | passed |
| test_second_segment_applies_to_its_day | passed |
| test_single_day_segment | passed |
| test_unmentioned_day_is_closed | passed |

Run them locally from this folder: `python -m unittest -v test_opening_hours.py`.
