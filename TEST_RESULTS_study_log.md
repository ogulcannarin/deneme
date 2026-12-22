# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_study_log.py`, the acceptance suite the task owner approved before any code was written (tsfe066f68cf4a).
- Run: docker sandbox, `python -m unittest -v test_study_log.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python study_tracker.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_without_date_is_today | passed |
| test_course_sum_in_same_week | passed |
| test_courses_of_one_week_together | passed |
| test_courses_of_one_week_together_in_program | passed |
| test_default_day_is_today | passed |
| test_empty_log_has_no_weeks | passed |
| test_every_week_listed_in_program | passed |
| test_every_week_with_records_listed | passed |
| test_fractional_hours_kept | passed |
| test_fractional_sum_in_program | passed |
| test_multi_word_course_in_program | passed |
| test_multi_word_course_name | passed |
| test_next_monday_starts_new_week | passed |
| test_report_shows_weekly_course_totals | passed |
| test_session_stored_under_its_monday | passed |
| test_sessions_kept_in_file | passed |
| test_sessions_survive_restart | passed |
| test_sunday_belongs_to_monday_week | passed |

Run them locally from this folder: `python -m unittest -v test_study_log.py`.
