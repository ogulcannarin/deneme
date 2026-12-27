# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_charge_planner.py`, the acceptance suite the task owner approved before any code was written (ts62bee39fdf29).
- Run: docker sandbox, `python -m unittest -v test_charge_planner.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_cost_mixed_slots_per_vehicle | passed |
| test_delivered_energy_equals_request | passed |
| test_nearer_departure_first | passed |
| test_night_cost_rates | passed |
| test_night_hour_edges | passed |
| test_night_shift_into_night_hours | passed |
| test_night_window_without_midnight | passed |
| test_no_night_slot_before_departure | passed |
| test_plan_takes_requests_as_input | passed |
| test_plan_to_cost_end_to_end | passed |
| test_power_limit_exact_edge | passed |
| test_power_limit_never_exceeded | passed |
| test_request_keeps_inputs | passed |
| test_slot_length_from_caller_15min | passed |
| test_slot_must_end_by_departure | passed |
| test_unfit_request_unscheduled | passed |
| test_vehicle_power_sets_slot_power | passed |

Run them locally from this folder: `python -m unittest -v test_charge_planner.py`.
