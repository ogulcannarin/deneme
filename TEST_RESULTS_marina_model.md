# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_marina_model.py`, the acceptance suite the task owner approved before any code was written (ts718aa53fb154).
- Run: docker sandbox, `python -m unittest -v test_marina_model.py`.
- Result: 51 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python marina.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_berth_is_listed_after_adding | passed |
| test_berth_keeps_number_and_max_length | passed |
| test_berth_rejects_zero_or_negative_length | passed |
| test_bill_charges_days_times_length_times_meter_fee | passed |
| test_bill_counts_at_least_one_day | passed |
| test_bill_negative_fee_refused | passed |
| test_bill_zero_rates_give_zero_total | passed |
| test_boat_and_owner_are_listed | passed |
| test_boat_keeps_name_length_owner_contact | passed |
| test_boat_longer_than_berth_is_refused | passed |
| test_boat_rejects_zero_or_negative_length | passed |
| test_check_in_accepts_boat_equal_to_max_length | passed |
| test_check_in_allows_departure_day_as_arrival | passed |
| test_check_in_allows_same_dates_on_other_berth | passed |
| test_check_in_departure_before_arrival_refused | passed |
| test_check_in_records_stay | passed |
| test_check_in_refuses_boat_longer_than_berth | passed |
| test_check_in_refuses_overlapping_stay | passed |
| test_check_in_refuses_stay_inside_other_stay | passed |
| test_check_in_unknown_boat_or_berth_raises_keyerror | passed |
| test_checkin_on_departure_day_accepted | passed |
| test_checkout_before_arrival_refused | passed |
| test_checkout_sets_departure | passed |
| test_custom_file_path | passed |
| test_data_kept_after_restart | passed |
| test_default_file_is_marina_json | passed |
| test_input_end_ends_program | passed |
| test_invalid_date_is_reported | passed |
| test_invalid_input_keeps_going | passed |
| test_load_missing_file_gives_empty_marina | passed |
| test_mark_paid_sets_flag_only | passed |
| test_mark_paid_unknown_stay_raises_keyerror | passed |
| test_no_fitting_berth_says_so | passed |
| test_open_stay_blocks_later_dates | passed |
| test_overlapping_checkin_is_refused | passed |
| test_pay_marks_stay_paid | passed |
| test_record_usage_accepts_zero | passed |
| test_record_usage_refuses_negative | passed |
| test_record_usage_sets_values | passed |
| test_record_usage_unknown_stay_raises_keyerror | passed |
| test_save_load_keeps_records | passed |
| test_suggest_returns_berth_that_fits | passed |
| test_suggest_returns_none_when_no_berth_fits | passed |
| test_suggest_skips_occupied_berth | passed |
| test_suggest_treats_departure_day_as_free | passed |
| test_suggest_unknown_boat_raises_keyerror | passed |
| test_suggests_berth_long_enough | passed |
| test_typed_multi_word_names_are_taken_whole | passed |
| test_unpaid_excludes_paid_stays | passed |
| test_unpaid_lists_owner_and_amount | passed |
| test_usage_and_checkout_bill | passed |

Run them locally from this folder: `python -m unittest -v test_marina_model.py`.
