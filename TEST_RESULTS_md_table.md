# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_md_table.py`, the acceptance suite the task owner approved before any code was written (ts7fc83c728d5c).
- Run: docker sandbox, `python -m unittest -v test_md_table.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_alignment_markers | passed |
| test_cell_spaces_removed | passed |
| test_center_alignment_extra_space_right | passed |
| test_delimiter_cells_match_width | passed |
| test_delimiter_count_differs_raises | passed |
| test_escaped_pipe_is_literal_pipe | passed |
| test_escaped_pipe_written_and_counted | passed |
| test_every_line_has_pipe_form | passed |
| test_exactly_two_lines_accepted | passed |
| test_fewer_than_two_lines_raises | passed |
| test_header_aligned_like_column | passed |
| test_invalid_delimiter_raises | passed |
| test_leading_and_trailing_blank_lines_ignored | passed |
| test_left_and_none_align_left | passed |
| test_min_width_three | passed |
| test_optional_outer_pipes | passed |
| test_other_backslashes_kept | passed |
| test_parse_multiple_data_rows | passed |
| test_parse_returns_tuple_of_three_lists | passed |
| test_parse_splits_header_delimiter_and_data | passed |
| test_render_basic_layout | passed |
| test_render_no_trailing_newline | passed |
| test_right_alignment | passed |
| test_row_with_more_cells_raises | passed |
| test_short_row_padded_with_empty_strings | passed |
| test_single_dash_alignment_forms | passed |
| test_tidy_equals_render_of_parse | passed |
| test_tidy_keeps_escaped_pipe | passed |
| test_tidy_matches_request_example | passed |
| test_tidy_propagates_value_error | passed |
| test_trailing_whitespace_line_is_a_row | passed |
| test_width_is_longest_cell_with_header | passed |
| test_zero_data_rows | passed |
| test_zero_data_rows_render_header_and_delimiter_only | passed |

Run them locally from this folder: `python -m unittest -v test_md_table.py`.
