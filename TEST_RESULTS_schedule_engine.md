# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_schedule_engine.py`, the acceptance suite the task owner approved before any code was written (ts306207a9cbe2).
- Run: docker sandbox, `python -m unittest -v test_schedule_engine.py`.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_critical_chain | passed |
| test_critical_resource_aware | passed |
| test_critical_tasks_sorted_list | passed |
| test_cycle_valueerror | passed |
| test_delay_keeps_started_start_day | passed |
| test_delay_negative_valueerror | passed |
| test_delay_persists | passed |
| test_delay_task_recalculates | passed |
| test_delay_unknown_task_keyerror | passed |
| test_delay_zero_accepted | passed |
| test_dependency_order_example | passed |
| test_dependency_order_property | passed |
| test_leave_day_zero_accepted | passed |
| test_leave_last_before_first_valueerror | passed |
| test_leave_moves_start_to_working_day | passed |
| test_leave_negative_day_valueerror | passed |
| test_leave_persists | passed |
| test_leave_single_day_accepted | passed |
| test_negative_duration_valueerror | passed |
| test_non_critical_excluded | passed |
| test_person_leave_pauses_task | passed |
| test_person_no_overlap_property | passed |
| test_recalculated_schedule_valid_after_changes | passed |
| test_returns_integer_days | passed |
| test_same_person_no_overlap | passed |
| test_self_dependency_valueerror | passed |
| test_unknown_dependency_keyerror | passed |
| test_zero_duration_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_schedule_engine.py`.
