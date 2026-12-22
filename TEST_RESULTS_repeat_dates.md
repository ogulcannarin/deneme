# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_repeat_dates.py`, the acceptance suite the task owner approved before any code was written (tsaea9a634c345).
- Run: docker sandbox, `python -m unittest -v test_repeat_dates.py`.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_count_limit_counts_from_start_when_start_not_listed | passed |
| test_count_limit_daily | passed |
| test_count_limit_exact_count_allowed | passed |
| test_count_limit_k1 | passed |
| test_count_limit_monthly_skips_not_counted | passed |
| test_count_limit_weekly | passed |
| test_count_limit_with_step | passed |
| test_daily_inclusive_both_ends | passed |
| test_daily_n_every_nth_day | passed |
| test_daily_n_one_is_daily | passed |
| test_empty_weekday_list_raises | passed |
| test_example_monthly_skips_short_months | passed |
| test_invalid_k_raises | passed |
| test_invalid_n_raises | passed |
| test_invalid_rule_name_raises | passed |
| test_invalid_rule_raises_even_when_until_before_start | passed |
| test_monthly_day30_skips_feb | passed |
| test_monthly_last_each_month | passed |
| test_monthly_last_leap_february | passed |
| test_monthly_leap_feb29 | passed |
| test_monthly_same_day | passed |
| test_monthly_skips_missing_day_feb29 | passed |
| test_next_after_daily_excludes_day | passed |
| test_next_after_day_before_start_returns_start | passed |
| test_next_after_invalid_rule_raises | passed |
| test_next_after_none_at_last_occurrence | passed |
| test_next_after_none_past_limit | passed |
| test_next_after_skips_non_occurrence_day | passed |
| test_next_after_unlimited | passed |
| test_next_after_weekly_with_limit_counting | passed |
| test_next_after_within_limit | passed |
| test_next_after_yearly_leap | passed |
| test_result_is_date_values_increasing | passed |
| test_single_day_until_equals_start | passed |
| test_unknown_weekday_raises | passed |
| test_until_before_start_empty | passed |
| test_weekly_duplicate_day_counts_once | passed |
| test_weekly_listed_days | passed |
| test_weekly_start_not_listed_not_counted | passed |
| test_yearly_leap_day_only_leap_years | passed |
| test_yearly_same_month_day | passed |

Run them locally from this folder: `python -m unittest -v test_repeat_dates.py`.
