# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_league_table.py`, the acceptance suite the task owner approved before any code was written (ts590b89d188cd).
- Run: docker sandbox, `python -m unittest -v test_league_table.py`.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_counters_sum_over_several_matches | passed |
| test_draw_gives_one_point_to_each_team | passed |
| test_duplicate_team_name_raises_value_error | passed |
| test_equal_points_and_difference_ordered_by_goals_for | passed |
| test_equal_points_ordered_by_goal_difference | passed |
| test_failed_record_stores_nothing | passed |
| test_form_counts_results_from_away_side | passed |
| test_form_default_length_is_five | passed |
| test_form_lists_results_oldest_left_newest_right | passed |
| test_form_n_selects_last_n_matches | passed |
| test_form_unknown_team_raises_key_error | passed |
| test_form_with_fewer_matches_returns_all_results | passed |
| test_form_with_no_matches_is_empty_string | passed |
| test_head_to_head_points_break_full_tie | passed |
| test_higher_points_listed_first | passed |
| test_negative_away_goals_raise_value_error | passed |
| test_negative_home_goals_raise_value_error | passed |
| test_new_league_lists_every_team_with_zero_counters | passed |
| test_remaining_tie_ordered_by_name_after_head_to_head | passed |
| test_repeated_ordered_pair_raises_value_error | passed |
| test_reversed_pair_is_a_separate_match | passed |
| test_same_team_raises_value_error | passed |
| test_turkish_order_puts_c_cedilla_before_z | passed |
| test_turkish_order_puts_c_cedilla_between_c_and_d | passed |
| test_unknown_away_team_raises_key_error | passed |
| test_unknown_home_team_raises_key_error | passed |
| test_unknown_team_error_takes_precedence_over_same_team | passed |
| test_win_gives_three_points_and_counts_goals | passed |
| test_zero_goals_are_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_league_table.py`.
