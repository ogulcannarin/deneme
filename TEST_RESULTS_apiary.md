# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_apiary.py`, the acceptance suite the task owner approved before any code was written (ts9608a1b5c040).
- Run: docker sandbox, `python -m unittest -v test_apiary.py`.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python apiary.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_hive_blank_name_refused | passed |
| test_add_hive_ids_start_at_one | passed |
| test_add_maintenance_unknown_hive_keyerror | passed |
| test_debt_of_unknown_buyer_zero | passed |
| test_debts_lists_only_buyers_with_debt | passed |
| test_empty_store_honey_total_zero | passed |
| test_harvest_small_positive_accepted | passed |
| test_harvest_unknown_hive_keyerror | passed |
| test_harvest_zero_or_negative_refused | passed |
| test_harvests_add_up | passed |
| test_hive_name_of_several_words_accepted | passed |
| test_latest_maintenance_entry_counts | passed |
| test_maintained_exactly_days_ago_not_listed | passed |
| test_negative_days_refused | passed |
| test_never_maintained_hives_listed_in_id_order | passed |
| test_overpayment_refused_nothing_recorded | passed |
| test_paid_sale_creates_no_debt | passed |
| test_payment_equal_to_debt_allowed | passed |
| test_payment_reduces_debt | passed |
| test_payment_without_debt_refused | passed |
| test_payment_zero_or_negative_refused | passed |
| test_program_blank_name_refused | passed |
| test_program_hives_kept_after_restart | passed |
| test_program_honey_kept | passed |
| test_program_idle_lists_never_maintained | passed |
| test_program_idle_negative_refused | passed |
| test_program_maintenance_kept | passed |
| test_program_overpayment_refused | passed |
| test_program_oversale_refused | passed |
| test_program_paid_sale_no_debt | passed |
| test_program_payments_reduce_and_clear_debt | passed |
| test_program_sale_shows_honey_and_debt | passed |
| test_program_unknown_hive_refused | passed |
| test_program_zero_harvest_refused | passed |
| test_records_kept_after_reopen | passed |
| test_sale_above_stock_refused_nothing_recorded | passed |
| test_sale_kg_zero_or_negative_refused | passed |
| test_sale_negative_price_refused | passed |
| test_sale_of_exact_stock_allowed | passed |
| test_sale_reduces_total_honey | passed |
| test_sale_zero_price_accepted | passed |
| test_several_word_buyer_debt | passed |
| test_unpaid_sale_debt_is_kg_times_price | passed |
| test_zero_days_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_apiary.py`.
