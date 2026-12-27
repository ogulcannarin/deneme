# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_irrigation_planner.py`, the acceptance suite the task owner approved before any code was written (ts0a084b4e8519).
- Run: docker sandbox, `python -m unittest -v test_irrigation_planner.py`.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_area_scales_volume | passed |
| test_empty_field_list | passed |
| test_exact_balance_gives_zero | passed |
| test_largest_gap_gets_priority | passed |
| test_negative_quota_raises_value_error | passed |
| test_net_need_formula_gives_cubic_metres | passed |
| test_partial_allocation_to_next_field | passed |
| test_plan_has_every_field_including_zero_need | passed |
| test_priority_uses_mm_gap_not_volume | passed |
| test_quota_equal_to_demand_waters_all | passed |
| test_rain_counts_in_priority_gap | passed |
| test_rain_reduces_need | passed |
| test_rain_surplus_gives_zero | passed |
| test_remaining_fields_served_in_deprivation_order | passed |
| test_report_matches_plan_when_short | passed |
| test_report_shows_used_quota_and_unused | passed |
| test_second_run_gets_full_quota | passed |
| test_slightly_negative_quota_raises_value_error | passed |
| test_total_never_exceeds_quota | passed |
| test_zero_quota_allowed | passed |

Run them locally from this folder: `python -m unittest -v test_irrigation_planner.py`.
