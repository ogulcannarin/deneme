# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_expense_record.py`, the acceptance suite the task owner approved before any code was written (ts248f1d1455ee).
- Run: docker sandbox, `python -m unittest -v test_expense_record.py`.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_id_rejected | passed |
| test_add_then_all_contains | passed |
| test_all_sorted_by_day_then_id | passed |
| test_attributes_hold_arguments | passed |
| test_by_category_bad_format | passed |
| test_by_category_omits_empty | passed |
| test_by_category_totals | passed |
| test_category_empty_rejected | passed |
| test_category_non_lowercase_rejected | passed |
| test_cents_below_one_rejected | passed |
| test_day_bad_format_rejected | passed |
| test_day_day_range | passed |
| test_day_month_range | passed |
| test_day_no_calendar_check | passed |
| test_delete_missing_raises_keyerror | passed |
| test_delete_removes | passed |
| test_equal_when_all_fields_equal | passed |
| test_from_csv_duplicate_id | passed |
| test_from_csv_invalid_record | passed |
| test_from_csv_non_integer_number | passed |
| test_from_csv_round_trip | passed |
| test_from_csv_wrong_field_count | passed |
| test_from_csv_wrong_header | passed |
| test_id_below_one_rejected | passed |
| test_largest_negative_rejected | passed |
| test_largest_order | passed |
| test_largest_zero_empty | passed |
| test_month_number_range | passed |
| test_month_total_bad_format | passed |
| test_month_total_empty_zero | passed |
| test_month_total_sums_month | passed |
| test_record_first_id_is_one | passed |
| test_record_id_is_max_plus_one | passed |
| test_record_invalid_day_raises | passed |
| test_record_returns_and_stores | passed |
| test_service_keeps_repo | passed |
| test_to_csv_exact_text | passed |

Run them locally from this folder: `python -m unittest -v test_expense_record.py`.
