# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_rental_rules.py`, the acceptance suite the task owner approved before any code was written (ts4c58e015bdf8).
- Run: docker sandbox, `python -m unittest -v test_rental_rules.py`.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python rental.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_costume_recorded_with_size_fee_deposit | passed |
| test_customer_full_name_kept_in_due_list | passed |
| test_due_on_lists_only_that_last_day | passed |
| test_due_on_tuple_contents | passed |
| test_finish_repair_unknown_keyerror | passed |
| test_hand_over_unknown_keyerror | passed |
| test_is_in_repair_flag_follows_repair | passed |
| test_last_day_before_first_rejected | passed |
| test_late_days_counts_days_after_last_day | passed |
| test_late_fee_per_late_day | passed |
| test_negative_daily_fee_rejected | passed |
| test_negative_deposit_rejected | passed |
| test_negative_repair_fee_rejected | passed |
| test_no_overlap_for_adjacent_days | passed |
| test_one_day_late_charges_one_daily_fee | passed |
| test_other_costume_same_days_allowed | passed |
| test_overlap_when_one_range_inside_other | passed |
| test_overlap_when_ranges_share_end_day | passed |
| test_program_add_costume_shows_values | passed |
| test_program_add_customer_shows_full_name | passed |
| test_program_due_default_today | passed |
| test_program_due_lists_reservation_of_day | passed |
| test_program_hand_over_shows_out | passed |
| test_program_list_costumes_all | passed |
| test_program_list_shows_out_after_hand_over | passed |
| test_program_list_shows_repair_status | passed |
| test_program_negative_refund_shown_as_owed | passed |
| test_program_overlap_refused | passed |
| test_program_records_kept_after_restart | passed |
| test_program_repair_costume_not_reserved | passed |
| test_program_repair_start_shows_conflict | passed |
| test_program_reserve_shows_costume_customer_dates | passed |
| test_program_return_shows_settlement | passed |
| test_records_persist_after_reopen | passed |
| test_refund_negative_when_fees_exceed_deposit | passed |
| test_repair_fee_deducted_from_deposit | passed |
| test_repair_state_persists_after_reopen | passed |
| test_reserve_allowed_day_after_end | passed |
| test_reserve_allowed_day_before_start | passed |
| test_reserve_refused_for_identical_range | passed |
| test_reserve_refused_when_first_day_is_last_day_of_old | passed |
| test_reserve_refused_when_last_day_is_first_day_of_new | passed |
| test_reserve_refused_when_range_contains_old | passed |
| test_reserve_refused_when_range_inside_old | passed |
| test_reserve_refused_while_in_repair | passed |
| test_reserve_unknown_costume_keyerror | passed |
| test_reserve_unknown_customer_keyerror | passed |
| test_return_on_last_day_no_late_fee | passed |
| test_return_result_has_all_keys | passed |
| test_return_unknown_reservation_keyerror | passed |
| test_returned_reservation_not_due | passed |
| test_send_to_repair_keeps_reservation | passed |
| test_send_to_repair_unknown_keyerror | passed |
| test_single_day_range_accepted | passed |
| test_zero_fee_and_deposit_accepted | passed |
| test_zero_repair_fee_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_rental_rules.py`.
