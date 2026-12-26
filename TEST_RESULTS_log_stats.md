# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_log_stats.py`, the acceptance suite the task owner approved before any code was written (ts1b7010de6263).
- Run: docker sandbox, `python -m unittest -v test_log_stats.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python log_report.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_empty_window_counts_in_average | passed |
| test_empty_window_exactly_three_times_no_spike | passed |
| test_error_rate_counts_only_5xx | passed |
| test_error_rate_zero_without_5xx | passed |
| test_escaped_quote_in_referrer_and_agent_counted | passed |
| test_escaped_quote_in_request_counted | passed |
| test_gap_average_uses_timestamps_not_line_order | passed |
| test_ip_counts_per_address | passed |
| test_large_file_read_as_stream | passed |
| test_larger_window_merges_requests | passed |
| test_long_gap_between_requests_handled | passed |
| test_min_requests_above_count_drops_spike | passed |
| test_min_requests_does_not_change_counts | passed |
| test_min_requests_keeps_spike_at_minimum | passed |
| test_min_requests_none_is_default | passed |
| test_missing_file_raises_file_not_found | passed |
| test_program_bad_window_exit_2 | passed |
| test_program_escaped_quote_line_counted | passed |
| test_program_min_requests_hides_small_spike | passed |
| test_program_min_requests_keeps_spike_at_minimum | passed |
| test_program_missing_file_exit_2 | passed |
| test_program_no_future_warning | passed |
| test_program_shows_all_three_results | passed |
| test_program_shows_unreadable_line_count | passed |
| test_program_spike_time_shown_as_utc | passed |
| test_program_window_option_merges_requests | passed |
| test_spike_not_reported_at_exactly_three_times | passed |
| test_spike_reported_above_three_times_average | passed |
| test_spike_window_starts_aligned_to_minute_by_default | passed |
| test_total_requests_counts_all | passed |
| test_unreadable_lines_counted_blank_not | passed |
| test_window_seconds_negative_is_value_error | passed |
| test_window_seconds_one_accepted | passed |
| test_window_seconds_zero_is_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_log_stats.py`.
