# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_subscription.py`, the acceptance suite the task owner approved before any code was written (ts9a736e9bf4d7).
- Run: docker sandbox, `python -m unittest -v test_subscription.py`.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_advance_to_earlier_day_raises | passed |
| test_advance_to_same_day_is_noop | passed |
| test_cancel_active_stays_active_until_billing_day | passed |
| test_cancel_past_due_is_immediate | passed |
| test_cancel_trialing_is_immediate | passed |
| test_cancel_when_already_cancelled_raises | passed |
| test_cancel_with_pending_cancellation_raises | passed |
| test_cancelled_after_retries_stays_cancelled | passed |
| test_card_change_applies_to_unprocessed_days | passed |
| test_example_charges_24_54_84 | passed |
| test_invalid_card_on_billing_day_sets_past_due | passed |
| test_next_billing_day_moves_30_days | passed |
| test_no_day_processed_without_advance | passed |
| test_no_trial_charges_start_day_at_creation | passed |
| test_pending_cancel_applies_on_billing_day_without_charge | passed |
| test_price_must_be_positive_int | passed |
| test_retries_exhausted_cancels_on_day_27 | passed |
| test_retry_next_day_success_records_charge | passed |
| test_retry_third_day_success_keeps_anchor | passed |
| test_set_card_valid_does_not_process_days | passed |
| test_status_active_without_trial | passed |
| test_status_is_read_only | passed |
| test_status_trialing_until_first_billing_day | passed |
| test_status_trialing_with_trial | passed |
| test_trial_creation_has_no_charge | passed |
| test_trial_days_must_be_non_negative_int | passed |

Run them locally from this folder: `python -m unittest -v test_subscription.py`.
