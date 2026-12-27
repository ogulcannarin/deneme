# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_milk_cooperative.py`, the acceptance suite the task owner approved before any code was written (ts3cb91e7af96c).
- Run: docker sandbox, `python -m unittest -v test_milk_cooperative.py`.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_capacity_exact_fill_accepted | passed |
| test_capacity_is_per_tank | passed |
| test_capacity_not_freed_without_empty | passed |
| test_capacity_one_liter_over_rejected | passed |
| test_capacity_rejection_keeps_stored_amount | passed |
| test_delivery_stores_fields | passed |
| test_empty_tank_frees_capacity_example | passed |
| test_empty_tank_keeps_payments | passed |
| test_empty_tank_sets_stored_to_zero | passed |
| test_fat_at_minimum_accepted | passed |
| test_fat_below_minimum_rejected | passed |
| test_monthly_empty_month | passed |
| test_monthly_excludes_other_months | passed |
| test_monthly_excludes_rejected_low_fat | passed |
| test_monthly_month_range | passed |
| test_monthly_sums_per_producer | passed |
| test_monthly_total_uses_prices | passed |
| test_negative_liters_rejected | passed |
| test_price_for_below_minimum_rejected | passed |
| test_price_formula_full_fat | passed |
| test_price_lower_fat_factor | passed |
| test_price_proportional_to_liters | passed |
| test_recorded_price_equals_price_for | passed |
| test_rejected_low_fat_not_stored | passed |
| test_small_positive_liters_accepted | passed |
| test_zero_liters_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_milk_cooperative.py`.
