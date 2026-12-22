# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_birthday_book.py`, the acceptance suite the task owner approved before any code was written (ts0896c4939a67).
- Run: docker sandbox, `python -m unittest -v test_birthday_book.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_impossible_date_raises_value_error | passed |
| test_add_invalid_format_raises_value_error | passed |
| test_add_name_with_several_words | passed |
| test_add_records_friend | passed |
| test_all_lists_every_friend | passed |
| test_birthday_today_is_included | passed |
| test_birthdays_survive_restart | passed |
| test_cli_add_records_friend | passed |
| test_cli_list_shows_name_and_date | passed |
| test_cli_upcoming_shows_only_window | passed |
| test_cli_upcoming_with_days_argument | passed |
| test_days_argument_sets_window | passed |
| test_days_zero_only_today | passed |
| test_default_window_is_30_days_inclusive | passed |
| test_passed_birthday_this_year_excluded | passed |
| test_returns_name_and_date_tuples | passed |
| test_sorted_nearest_first | passed |
| test_wraps_over_year_end | passed |

Run them locally from this folder: `python -m unittest -v test_birthday_book.py`.
