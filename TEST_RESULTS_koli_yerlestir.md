# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_koli_yerlestir.py`, the acceptance suite the task owner approved before any code was written (tsa0bad43449c0).
- Run: docker sandbox, `python -m unittest -v test_koli_yerlestir.py`.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python koli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_box_lines_numbered_and_named | passed |
| test_empty_input_total_line | passed |
| test_empty_lines_counted_in_line_number | passed |
| test_equal_weights_keep_input_order | passed |
| test_exact_full_box_accepts_item | passed |
| test_first_fit_not_next_fit | passed |
| test_first_oversized_item_named | passed |
| test_heavier_items_first | passed |
| test_invalid_capacity_exit_2 | passed |
| test_invalid_line_beats_oversized_item | passed |
| test_item_equal_to_capacity_accepted | passed |
| test_item_heavier_than_capacity_raises | passed |
| test_leading_zero_weight_valid | passed |
| test_missing_file_message | passed |
| test_name_empty_or_no_semicolon_invalid | passed |
| test_name_spaces_removed_and_utf8_read | passed |
| test_name_with_semicolon | passed |
| test_new_box_opened_at_end | passed |
| test_no_items_gives_empty_list | passed |
| test_non_positive_capacity_raises | passed |
| test_non_positive_weight_raises | passed |
| test_oversized_item_message_and_exit | passed |
| test_returns_boxes_with_names_and_total | passed |
| test_space_only_line_skipped | passed |
| test_total_line | passed |
| test_utf8_name_read | passed |
| test_weight_not_plain_digits_invalid | passed |

Run them locally from this folder: `python -m unittest -v test_koli_yerlestir.py`.
