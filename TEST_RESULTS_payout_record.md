# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_payout_record.py`, the acceptance suite the task owner approved before any code was written (tsb2f41379dab4).
- Run: docker sandbox, `python -m unittest -v test_payout_record.py`.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_and_all_sorted_by_day_then_id | passed |
| test_add_duplicate_id_raises | passed |
| test_by_category_omits_absent_categories | passed |
| test_by_category_rejects_bad_month | passed |
| test_by_category_sums_per_category | passed |
| test_category_accepts_lowercase_letters | passed |
| test_category_rejects_empty_or_other_characters | passed |
| test_cents_one_accepted_below_one_rejected | passed |
| test_day_accepts_valid_boundaries | passed |
| test_day_rejects_day_outside_1_31 | passed |
| test_day_rejects_month_outside_1_12 | passed |
| test_day_rejects_wrong_shape | passed |
| test_expense_attributes_and_equality | passed |
| test_from_csv_duplicate_id_raises | passed |
| test_from_csv_field_count_raises | passed |
| test_from_csv_header_only_gives_empty_repo | passed |
| test_from_csv_invalid_record_raises | passed |
| test_from_csv_rejects_non_plain_integers | passed |
| test_from_csv_round_trip | passed |
| test_from_csv_wrong_header_raises | passed |
| test_id_must_be_at_least_one | passed |
| test_largest_more_than_available | passed |
| test_largest_negative_raises | passed |
| test_largest_order_cents_desc_then_id_asc | passed |
| test_largest_zero_returns_empty_list | passed |
| test_month_number_must_be_01_to_12 | passed |
| test_month_total_rejects_bad_format | passed |
| test_month_total_sums_month | passed |
| test_month_total_zero_when_no_expense | passed |
| test_record_first_id_is_one | passed |
| test_record_id_is_max_plus_one | passed |
| test_record_invalid_day_raises | passed |
| test_record_returns_and_stores | passed |
| test_remove_existing_record | passed |
| test_remove_missing_id_raises_key_error | passed |
| test_to_csv_empty_repo_only_header | passed |
| test_to_csv_exact_text | passed |
| test_to_csv_orders_by_id | passed |

Run them locally from this folder: `python -m unittest -v test_payout_record.py`.
