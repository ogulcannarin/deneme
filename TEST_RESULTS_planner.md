# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_planner.py`, the acceptance suite the task owner approved before any code was written (tsefc080d2c0bb).
- Run: docker sandbox, `python -m unittest -v test_planner.py`.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_breakdown_finished_order_not_replanned | passed |
| test_breakdown_keeps_done_work | passed |
| test_breakdown_late_reported_after_replan | passed |
| test_breakdown_marks_machine_not_operational | passed |
| test_breakdown_unknown_machine_keyerror | passed |
| test_completion_is_today_plus_days | passed |
| test_each_order_assigned_to_one_machine | passed |
| test_earliest_completion_machine_chosen | passed |
| test_earliest_due_first_not_by_id | passed |
| test_earliest_due_first_on_machine | passed |
| test_late_list_contains_only_late_orders | passed |
| test_late_reported_when_completion_after_due | passed |
| test_machine_capacity_zero_accepted | passed |
| test_machine_negative_capacity_rejected | passed |
| test_material_not_in_stock_not_planned | passed |
| test_on_time_order_not_reported | passed |
| test_one_order_at_a_time_on_machine | passed |
| test_order_material_qty_zero_accepted_and_fields_kept | passed |
| test_order_negative_material_qty_rejected | passed |
| test_order_negative_work_rejected | passed |
| test_order_not_planned_without_stock | passed |
| test_order_work_zero_rejected | passed |
| test_stock_competition_earliest_due_first | passed |
| test_stock_earliest_due_first_not_by_id | passed |
| test_stock_exact_amount_planned | passed |
| test_two_machines_share_orders | passed |
| test_zero_capacity_machine_gets_no_order | passed |

Run them locally from this folder: `python -m unittest -v test_planner.py`.
