# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_store.py`, the acceptance suite the task owner approved before any code was written (ts5c567e997b94).
- Run: docker sandbox, `python -m unittest -v test_store.py`.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python surucu_kursu.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_candidate_clash_refused_in_program | passed |
| test_candidate_ids_start_at_one | passed |
| test_count_below_one_refused | passed |
| test_done_lesson_reduces_remaining_in_program | passed |
| test_done_lessons_reduce_remaining_one_hour_each | passed |
| test_due_date_equal_to_date_not_overdue | passed |
| test_each_candidate_keeps_own_required_hours | passed |
| test_exam_allowed_at_zero_hours | passed |
| test_exam_and_installments_remain_for_new_instance | passed |
| test_exam_refused_while_hours_left | passed |
| test_exam_refused_with_hours_left_in_program | passed |
| test_exam_results_in_order_with_fail | passed |
| test_exam_results_kept_after_restart_in_program | passed |
| test_exam_unknown_candidate_key_error | passed |
| test_fee_payment_and_overdue_in_program | passed |
| test_half_hour_apart_clashes | passed |
| test_installments_are_monthly_with_equal_amounts | passed |
| test_installments_unknown_candidate_key_error | passed |
| test_instructor_and_vehicle_ids_start_at_one | passed |
| test_instructor_clash_refused_in_program | passed |
| test_leftover_goes_to_last_installment | passed |
| test_lessons_and_hours_remain_for_new_instance | passed |
| test_one_hour_apart_does_not_clash | passed |
| test_other_day_same_time_no_clash | passed |
| test_paid_installment_leaves_overdue | passed |
| test_pay_unknown_installment_key_error | passed |
| test_refused_lesson_stores_nothing | passed |
| test_registered_records_are_listed_after_restart | passed |
| test_remaining_equals_required_hours | passed |
| test_same_candidate_same_time_refused | passed |
| test_same_instructor_same_time_refused | passed |
| test_same_vehicle_same_time_refused | passed |
| test_schedule_returns_increasing_ids | passed |
| test_schedule_unknown_candidate_key_error | passed |
| test_scheduled_lesson_not_done | passed |
| test_second_done_mark_refused | passed |
| test_second_done_mark_refused_in_program | passed |
| test_single_installment_accepted | passed |
| test_unknown_candidate_message_in_program | passed |
| test_unknown_candidate_remaining_is_key_error | passed |
| test_unknown_lesson_done_key_error | passed |

Run them locally from this folder: `python -m unittest -v test_store.py`.
