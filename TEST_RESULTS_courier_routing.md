# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_courier_routing.py`, the acceptance suite the task owner approved before any code was written (ts0fea544b0d1d).
- Run: docker sandbox, `python -m unittest -v test_courier_routing.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_arrival_equal_to_deadline_is_not_late | passed |
| test_arrival_just_after_deadline_is_late | passed |
| test_courier_without_stops_gets_empty_route | passed |
| test_default_traffic_and_speed_give_no_lateness | passed |
| test_density_multiplies_travel_time | passed |
| test_higher_priority_visited_first_even_if_farther | passed |
| test_minutes_per_km_scales_arrival | passed |
| test_plan_routes_assigns_each_stop_to_its_courier | passed |
| test_replan_keeps_each_stop_exactly_once | passed |
| test_replan_keeps_stop_late_when_no_courier_can_reach_it | passed |
| test_replan_moves_late_stop_earlier_in_same_route | passed |
| test_replan_moves_late_stop_to_other_courier_that_reaches_it | passed |
| test_same_priority_stops_ordered_by_shortest_travel_time | passed |
| test_start_time_shifts_arrivals | passed |
| test_stop_is_late_when_arrival_after_deadline | passed |
| test_traffic_density_changes_route_choice | passed |
| test_unknown_courier_raises_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_courier_routing.py`.
