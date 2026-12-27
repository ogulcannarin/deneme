# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_blood_bank.py`, the acceptance suite the task owner approved before any code was written (ts17b9c179cdb5).
- Run: docker sandbox, `python -m unittest -v test_blood_bank.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_donation_stock_counts_units | passed |
| test_alert_after_stock_decrease | passed |
| test_alert_ignores_expired_units | passed |
| test_alert_only_below_threshold_edge | passed |
| test_arrival_order_within_urgency_level | passed |
| test_compatibility_table_matches_abo_rh | passed |
| test_donation_does_not_allocate_by_itself | passed |
| test_earliest_expiry_used_first | passed |
| test_expired_units_never_allocated | passed |
| test_expired_units_not_counted | passed |
| test_expiry_today_is_usable | passed |
| test_invalid_group_add_donation_valueerror | passed |
| test_invalid_group_request_valueerror | passed |
| test_invalid_group_stock_valueerror | passed |
| test_invalid_group_threshold_valueerror | passed |
| test_low_stock_alert_text | passed |
| test_multiple_donations_add_up | passed |
| test_no_alert_when_no_group_low | passed |
| test_no_alert_without_threshold | passed |
| test_partial_service_leaves_rest_pending | passed |
| test_pending_rest_served_in_next_run | passed |
| test_process_without_requests_returns_empty_list | passed |
| test_record_fields | passed |
| test_request_does_not_take_stock | passed |
| test_request_returns_distinct_ints | passed |
| test_request_takes_only_compatible_units | passed |
| test_served_request_not_served_again | passed |
| test_stock_counts_only_requested_group | passed |
| test_threshold_zero_gives_no_alert | passed |
| test_urgent_request_served_first | passed |

Run them locally from this folder: `python -m unittest -v test_blood_bank.py`.
