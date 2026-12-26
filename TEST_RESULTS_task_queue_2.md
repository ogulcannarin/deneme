# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_task_queue.py`, the acceptance suite the task owner approved before any code was written (tsbea1884ca1f8).
- Run: docker sandbox, `python -m unittest -v test_task_queue.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_backoff_delay_doubles_after_each_failure | passed |
| test_dead_letters_empty_when_all_tasks_succeed | passed |
| test_dead_letters_lists_failed_tasks_in_failure_order | passed |
| test_dead_task_is_not_run_again | passed |
| test_delays_only_for_failed_attempts_before_success | passed |
| test_each_task_is_processed_once_by_one_worker | passed |
| test_failed_attempt_is_retried_and_succeeds | passed |
| test_failed_then_retried_task_is_not_a_duplicate | passed |
| test_first_retry_waits_exactly_base_delay | passed |
| test_max_attempts_counts_every_attempt_including_first | passed |
| test_run_without_tasks_returns_and_calls_nothing | passed |
| test_several_workers_run_attempts_at_the_same_time | passed |
| test_single_allowed_attempt_goes_to_dlq_without_delay | passed |
| test_succeeded_task_is_never_run_again | passed |
| test_successful_task_has_result_and_no_delay | passed |
| test_timed_out_attempt_counts_as_failed_and_is_retried | passed |
| test_timed_out_attempt_finishes_before_retry_starts | passed |
| test_timeout_on_every_attempt_moves_task_to_dlq | passed |

Run them locally from this folder: `python -m unittest -v test_task_queue.py`.
