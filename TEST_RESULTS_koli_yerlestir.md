# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_koli_yerlestir.py`, the acceptance suite the task owner approved before any code was written (ts3a9f30f824f2).
- Run: docker sandbox, `python -m unittest -v test_koli_yerlestir.py`.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python koli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_blank_lines_skipped_but_counted | passed |
| test_capacity_missing_exit_2 | passed |
| test_capacity_negative_exit_2 | passed |
| test_capacity_zero_exit_2 | passed |
| test_empty_file_shows_zero_total | passed |
| test_empty_name_invalid | passed |
| test_equal_weights_keep_input_order | passed |
| test_first_fit_uses_earliest_box | passed |
| test_first_invalid_line_stops_output | passed |
| test_full_box_accepts_exact_fill | passed |
| test_invalid_line_after_oversized_wins | passed |
| test_invalid_line_before_oversized_wins | passed |
| test_item_equal_capacity_accepted | passed |
| test_item_heavier_than_capacity_raises | passed |
| test_item_one_gram_over_capacity_refused | passed |
| test_line_without_semicolon_invalid | passed |
| test_lists_boxes_and_total | passed |
| test_missing_file_message | passed |
| test_name_with_spaces_and_semicolon | passed |
| test_negative_capacity_raises | passed |
| test_negative_weight_raises | passed |
| test_no_items_gives_empty_list | passed |
| test_oversized_item_shows_first_and_no_boxes | passed |
| test_program_item_exactly_capacity_fits | passed |
| test_result_shape_and_box_order | passed |
| test_same_weight_order_kept_in_program | passed |
| test_sorts_heavy_first_then_first_fit | passed |
| test_weight_fraction_invalid | passed |
| test_weight_negative_invalid | passed |
| test_weight_one_and_capacity_one_accepted | passed |
| test_weight_zero_invalid | passed |
| test_zero_capacity_raises | passed |
| test_zero_weight_raises | passed |

Run them locally from this folder: `python -m unittest -v test_koli_yerlestir.py`.
