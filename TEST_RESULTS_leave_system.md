# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_leave_system.py`, the acceptance suite the task owner approved before any code was written (tse7bc5097b055).
- Run: docker sandbox, `python -m unittest -v test_leave_system.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adjacent_period_is_allowed | passed |
| test_approval_rechecks_limit | passed |
| test_approved_overlap_refuses_new_request_at_limit_one | passed |
| test_end_before_start_raises_value_error | passed |
| test_fifteen_years_gives_twenty_six_days | passed |
| test_five_years_still_fourteen_days | passed |
| test_fourteen_years_still_twenty_days | passed |
| test_limit_two_allows_two_and_refuses_third | passed |
| test_long_service_gives_twenty_six_days | passed |
| test_longer_service_never_gives_fewer_days | passed |
| test_negative_years_raise_value_error | passed |
| test_new_employee_remaining_equals_entitlement | passed |
| test_new_request_is_pending | passed |
| test_one_year_gives_fourteen_days | passed |
| test_other_manager_cannot_decide | passed |
| test_other_team_leave_does_not_count | passed |
| test_pending_request_does_not_reduce_remaining | passed |
| test_pending_requests_do_not_block_each_other | passed |
| test_rejected_leave_does_not_count | passed |
| test_remaining_unknown_employee_raises_key_error | passed |
| test_report_lists_employees_sorted_by_id | passed |
| test_report_remaining_after_approval | passed |
| test_shared_single_day_counts_as_conflict | passed |
| test_single_day_request_is_accepted | passed |
| test_six_years_gives_twenty_days | passed |
| test_team_manager_approval_reduces_remaining | passed |
| test_team_manager_rejection_keeps_remaining | passed |
| test_unknown_employee_request_raises_key_error | passed |
| test_unknown_request_decision_raises_key_error | passed |
| test_zero_years_gives_zero_days | passed |

Run them locally from this folder: `python -m unittest -v test_leave_system.py`.
