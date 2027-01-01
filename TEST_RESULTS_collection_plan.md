# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_collection_plan.py`, the acceptance suite the task owner approved before any code was written (ts6ccf483eaf61).
- Run: docker sandbox, `python -m unittest -v test_collection_plan.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_breakdown_container_past_full_date_is_unassigned | passed |
| test_breakdown_keeps_existing_unassigned | passed |
| test_breakdown_load_within_capacity | passed |
| test_breakdown_moves_work_to_other_truck | passed |
| test_breakdown_no_room_goes_to_unassigned | passed |
| test_container_assigned_to_truck_with_capacity | passed |
| test_container_full_day_after_is_assigned | passed |
| test_container_full_on_day_is_unassigned | passed |
| test_container_over_capacity_is_unassigned | passed |
| test_containers_spread_across_trucks | passed |
| test_decreasing_records_give_none | passed |
| test_every_container_listed_once | passed |
| test_exact_capacity_is_accepted | passed |
| test_flat_records_give_none | passed |
| test_linear_increase_gives_crossing_date | passed |
| test_overflowed_container_is_unassigned | passed |
| test_readings_before_last_emptying_are_ignored | passed |
| test_single_reading_after_emptying_gives_none | passed |
| test_single_record_gives_none | passed |
| test_trend_uses_all_records_not_only_recent | passed |
| test_truck_keys_always_present | passed |
| test_truck_load_never_exceeds_capacity | passed |

Run them locally from this folder: `python -m unittest -v test_collection_plan.py`.
