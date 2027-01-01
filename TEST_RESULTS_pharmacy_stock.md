# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_pharmacy_stock.py`, the acceptance suite the task owner approved before any code was written (tsacb8cca4d075).
- Run: docker sandbox, `python -m unittest -v test_pharmacy_stock.py`.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_days_supplied_is_the_block_length | passed |
| test_dispense_reduces_stock | passed |
| test_dispense_returns_taken_batch | passed |
| test_empty_medicine_raises | passed |
| test_empty_patient_id_raises | passed |
| test_expired_batch_never_dispensed | passed |
| test_expired_batch_skipped_when_valid_exists | passed |
| test_expiry_today_still_valid | passed |
| test_insufficient_valid_stock_refused_nothing_taken | passed |
| test_latest_dispense_governs | passed |
| test_nearest_expiry_taken_first | passed |
| test_order_list_at_threshold_not_listed | passed |
| test_order_list_below_threshold | passed |
| test_order_list_counts_valid_only | passed |
| test_order_list_empty_when_none_low | passed |
| test_order_list_sorted | passed |
| test_other_medicine_not_blocked | passed |
| test_other_patient_not_blocked | passed |
| test_out_of_stock_refused_not_substituted | passed |
| test_partial_across_batches_in_expiry_order | passed |
| test_refused_repeat_takes_nothing | passed |
| test_repeat_allowed_when_supply_runs_out | passed |
| test_repeat_blocked_before_supply_runs_out | passed |
| test_suggest_excludes_empty_stock | passed |
| test_suggest_excludes_expired_only | passed |
| test_suggest_excludes_itself | passed |
| test_suggest_excludes_other_ingredient | passed |
| test_suggest_same_ingredient | passed |
| test_threshold_per_medicine | passed |

Run them locally from this folder: `python -m unittest -v test_pharmacy_stock.py`.
