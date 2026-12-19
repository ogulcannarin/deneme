# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_subtitle_tools.py`, the acceptance suite the task owner approved before any code was written (tsa27f160061f6).
- Run: docker sandbox, `python -m unittest -v test_subtitle_tools.py`.
- Result: 57 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_clean_compares_with_last_kept_cue | passed |
| test_clean_cuts_previous_end | passed |
| test_clean_different_text_not_merged | passed |
| test_clean_empty_returns_empty | passed |
| test_clean_equal_starts_keep_order | passed |
| test_clean_gap_boundary | passed |
| test_clean_leaves_input_unchanged | passed |
| test_clean_merged_end_is_later_end | passed |
| test_clean_merges_same_text_within_gap | passed |
| test_clean_no_cut_when_adjacent | passed |
| test_clean_overlap_same_text_merged | passed |
| test_clean_removes_zero_duration_previous | passed |
| test_clean_returns_new_objects | passed |
| test_clean_sorts_by_start | passed |
| test_clean_zero_gap_adjacent_merge | passed |
| test_cue_dataclass_fields | passed |
| test_number_line_value_ignored | passed |
| test_parse_accepts_leading_bom | passed |
| test_parse_block_without_text_rejected | passed |
| test_parse_crlf_line_endings | passed |
| test_parse_empty_returns_empty_list | passed |
| test_parse_end_before_start_rejected | passed |
| test_parse_end_equal_start_rejected | passed |
| test_parse_end_one_ms_after_start_accepted | passed |
| test_parse_error_reports_block_position | passed |
| test_parse_hours_99_accepted | passed |
| test_parse_millisecond_edges | passed |
| test_parse_minutes_59_accepted | passed |
| test_parse_minutes_60_rejected | passed |
| test_parse_missing_number_line_rejected | passed |
| test_parse_missing_time_line_rejected | passed |
| test_parse_multiline_text_joined_with_newline | passed |
| test_parse_multiple_blocks_in_order | passed |
| test_parse_non_numeric_number_line_rejected | passed |
| test_parse_one_or_more_blank_lines_separate_blocks | passed |
| test_parse_seconds_59_accepted | passed |
| test_parse_seconds_60_rejected | passed |
| test_parse_single_block_fields | passed |
| test_parse_single_digit_hours_rejected | passed |
| test_parse_time_conversion_to_ms | passed |
| test_parse_two_digit_milliseconds_rejected | passed |
| test_render_empty_returns_empty_string | passed |
| test_render_ends_with_single_newline | passed |
| test_render_hours_format | passed |
| test_render_multiline_text | passed |
| test_render_numbers_from_one_with_blank_line_between | passed |
| test_render_parse_round_trip | passed |
| test_render_single_cue_exact | passed |
| test_shift_clamps_start_to_zero | passed |
| test_shift_drops_cue_ending_at_zero | passed |
| test_shift_empty_returns_empty | passed |
| test_shift_keeps_cue_ending_after_zero | passed |
| test_shift_leaves_input_unchanged | passed |
| test_shift_negative_moves_cues | passed |
| test_shift_positive_moves_cues | passed |
| test_shift_returns_new_objects | passed |
| test_subtitle_error_is_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_subtitle_tools.py`.
