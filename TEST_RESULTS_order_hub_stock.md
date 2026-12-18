# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_order_hub_stock.py`, the acceptance suite the task owner approved before any code was written (tsb6f0a9ac483e).
- Run: docker sandbox, `python -m unittest -v test_order_hub_stock.py`.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_stock_accumulates | passed |
| test_cancel_paid_order_refunds_and_releases_stock | passed |
| test_charge_above_limit_declined | passed |
| test_charge_equal_to_limit_accepted | passed |
| test_charge_without_limit_succeeds | passed |
| test_create_order_paid_with_total | passed |
| test_create_order_reserves_stock | passed |
| test_get_order_returns_current_status | passed |
| test_insufficient_stock_raises_and_charges_nothing | passed |
| test_multi_sku_reserve_is_all_or_nothing | passed |
| test_payment_declined_cancels_order_and_restores_stock | passed |
| test_refund_marks_order_refunded | passed |
| test_refund_unknown_order_raises_key_error | passed |
| test_release_restores_stock | passed |
| test_reserve_decrements_available | passed |
| test_reserve_exact_available_allowed | passed |
| test_reserve_more_than_available_raises_value_error | passed |
| test_services_share_stock_across_orders | passed |
| test_total_equal_to_limit_is_paid | passed |
| test_total_one_above_limit_is_cancelled | passed |

Run them locally from this folder: `python -m unittest -v test_order_hub_stock.py`.
