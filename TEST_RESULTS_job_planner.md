# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_job_planner.py`, the acceptance suite the task owner approved before any code was written (tsd1ac09a8848d).
- Run: docker sandbox, `python -m unittest -v test_job_planner.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_critical_chain_sum | passed |
| test_critical_diamond_longest_branch | passed |
| test_critical_empty_zero | passed |
| test_critical_independent_jobs_max | passed |
| test_critical_rejects_bad_duration | passed |
| test_critical_rejects_cycle | passed |
| test_critical_rejects_self_dependency | passed |
| test_critical_rejects_unknown_dependency | passed |
| test_duration_fraction_rejected | passed |
| test_duration_negative_rejected | passed |
| test_duration_one_accepted | passed |
| test_duration_string_rejected | passed |
| test_duration_zero_rejected | passed |
| test_empty_jobs_gives_empty_schedule | passed |
| test_end_equals_start_plus_duration | passed |
| test_equal_duration_alphabetical_first | passed |
| test_example_schedule_matches_request | passed |
| test_first_job_starts_at_zero | passed |
| test_idle_worker_starts_ready_job_at_once | passed |
| test_job_starts_exactly_when_last_dependency_ends | passed |
| test_longer_ready_job_first | passed |
| test_makespan_empty_zero | passed |
| test_makespan_largest_end | passed |
| test_makespan_of_plan_result | passed |
| test_self_dependency_rejected | passed |
| test_single_worker_accepted | passed |
| test_started_job_not_preempted | passed |
| test_third_job_waits_for_free_worker | passed |
| test_three_job_cycle_rejected | passed |
| test_two_job_cycle_rejected | passed |
| test_two_workers_run_two_jobs_at_once | passed |
| test_unknown_dependency_rejected | passed |
| test_workers_negative_rejected | passed |
| test_workers_zero_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_job_planner.py`.
