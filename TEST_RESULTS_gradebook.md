# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_gradebook.py`, the acceptance suite the task owner approved before any code was written (ts08d08a0e0876).
- Run: docker sandbox, `python -m unittest -v test_gradebook.py`.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_category_drop_zero_accepted | passed |
| test_category_fields_and_default_drop | passed |
| test_category_is_frozen | passed |
| test_category_negative_drop_rejected | passed |
| test_category_negative_weight_rejected | passed |
| test_category_weight_one_accepted | passed |
| test_category_weight_zero_rejected | passed |
| test_duplicate_category_rejected | passed |
| test_excuse_missing_score_keyerror | passed |
| test_excuse_removes_score | passed |
| test_final_excludes_categories_without_scores | passed |
| test_final_none_after_all_scores_excused | passed |
| test_final_none_without_scores | passed |
| test_final_rounds_two_decimals | passed |
| test_final_uses_category_drop_lowest | passed |
| test_final_weighted_with_projects | passed |
| test_letter_just_below_bounds | passed |
| test_letter_lower_bounds_inclusive | passed |
| test_no_categories_rejected | passed |
| test_percent_drop_equal_to_count_keeps_one | passed |
| test_percent_drops_lowest_percentage | passed |
| test_percent_empty_is_none | passed |
| test_percent_keeps_one_score_when_dropping_all | passed |
| test_percent_tie_drops_earlier_score | passed |
| test_percent_without_dropping | passed |
| test_record_again_replaces_score | passed |
| test_record_bonus_points_accepted | passed |
| test_record_negative_points_rejected | passed |
| test_record_out_of_negative_rejected | passed |
| test_record_out_of_zero_rejected | passed |
| test_record_tiny_out_of_accepted | passed |
| test_record_unknown_category_keyerror | passed |
| test_record_zero_points_accepted | passed |
| test_replaced_score_keeps_list_position | passed |
| test_report_empty_gradebook_is_empty_list | passed |
| test_report_letter_uses_rounded_final | passed |
| test_report_omits_students_without_scores | passed |
| test_report_orders_best_first_ties_by_name | passed |
| test_worked_example_final | passed |

Run them locally from this folder: `python -m unittest -v test_gradebook.py`.
