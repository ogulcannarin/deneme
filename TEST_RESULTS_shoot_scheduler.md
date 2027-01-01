# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_shoot_scheduler.py`, the acceptance suite the task owner approved before any code was written (tsebdbe20e31c3).
- Run: docker sandbox, `python -m unittest -v test_shoot_scheduler.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_actor_unavailable_scene_unplaced | passed |
| test_actor_works_fewest_days | passed |
| test_bad_weather_day_skipped_when_later_one_is_bad | passed |
| test_day_scene_only_on_day_slot | passed |
| test_empty_scene_list | passed |
| test_every_placeable_scene_placed_exactly_once | passed |
| test_indoor_scene_not_moved_by_weather | passed |
| test_invalid_day_slot_rejected | passed |
| test_limit_negative_rejected | passed |
| test_limit_zero_rejected | passed |
| test_location_limits_day | passed |
| test_location_unavailable_scene_unplaced | passed |
| test_most_scenes_placed_before_fewest_actor_days | passed |
| test_night_scene_only_on_night_slot | passed |
| test_outdoor_moved_to_next_free_day | passed |
| test_outdoor_moves_to_earliest_later_free_day | passed |
| test_outdoor_on_non_bad_day_not_moved | passed |
| test_outdoor_without_later_free_day_unplaced | passed |
| test_plan_keeps_only_days_with_scenes | passed |
| test_scene_attributes | passed |
| test_scene_invalid_time_of_day_rejected | passed |
| test_scene_negative_hours_rejected | passed |
| test_scene_on_day_all_actors_available | passed |
| test_scene_tiny_positive_hours_accepted | passed |
| test_scene_without_matching_slot_unplaced | passed |
| test_scene_zero_hours_rejected | passed |
| test_single_scene_longer_than_limit_unplaced | passed |
| test_single_scene_placed | passed |
| test_sum_above_limit_rejected | passed |
| test_sum_equal_to_limit_allowed | passed |
| test_total_actor_days_over_all_actors_minimized | passed |
| test_unplaced_lists_only_impossible_scene | passed |

Run them locally from this folder: `python -m unittest -v test_shoot_scheduler.py`.
