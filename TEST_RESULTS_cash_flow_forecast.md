# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_cash_flow_forecast.py`, the acceptance suite the task owner approved before any code was written (ts61a0e2b70a35).
- Run: docker sandbox, `python -m unittest -v test_cash_flow_forecast.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_collection_counts_as_inflow | passed |
| test_debt_payment_counts_as_outflow | passed |
| test_expense_reduces_balance_on_its_day | passed |
| test_first_record_is_start_date_and_dates_are_consecutive | passed |
| test_income_adds_to_balance_on_its_day | passed |
| test_item_on_start_date_is_not_trend | passed |
| test_items_outside_window_are_ignored | passed |
| test_just_below_zero_is_a_shortfall | passed |
| test_last_day_of_window_item_is_included | passed |
| test_negative_balance_day_is_reported | passed |
| test_no_past_data_means_no_extrapolation | passed |
| test_no_shortfall_gives_empty_list | passed |
| test_opening_balance_is_starting_point | passed |
| test_past_collections_are_extrapolated | passed |
| test_past_expenses_are_extrapolated | passed |
| test_past_item_exactly_30_days_back_counts_and_31_days_back_does_not | passed |
| test_record_has_date_inflow_outflow_balance | passed |
| test_returns_90_daily_records | passed |
| test_same_day_items_add_up | passed |
| test_shortfall_dates_are_in_date_order_and_recovered_day_is_not_reported | passed |
| test_trend_added_to_scheduled_inflow | passed |
| test_zero_balance_is_not_a_shortfall | passed |

Run them locally from this folder: `python -m unittest -v test_cash_flow_forecast.py`.
