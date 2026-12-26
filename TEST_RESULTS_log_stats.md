# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_log_stats.py`, the acceptance suite the task owner approved before any code was written (ts68b72ebd1f85).
- Run: docker sandbox, `python -m unittest -v test_log_stats.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python log_report.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_error_rate_counts_only_5xx | passed |
| test_error_rate_zero_without_5xx | passed |
| test_ip_counts_per_address | passed |
| test_large_file_read_as_stream | passed |
| test_larger_window_merges_requests | passed |
| test_missing_file_raises_file_not_found | passed |
| test_program_bad_window_exit_2 | passed |
| test_program_missing_file_exit_2 | passed |
| test_program_shows_all_three_results | passed |
| test_program_window_option_merges_requests | passed |
| test_spike_not_reported_at_exactly_three_times | passed |
| test_spike_reported_above_three_times_average | passed |
| test_spike_window_starts_aligned_to_minute_by_default | passed |
| test_total_requests_counts_all | passed |
| test_window_seconds_negative_is_value_error | passed |
| test_window_seconds_one_accepted | passed |
| test_window_seconds_zero_is_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_log_stats.py`.
