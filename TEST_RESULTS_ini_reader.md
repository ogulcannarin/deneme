# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_ini_reader.py`, the acceptance suite the task owner approved before any code was written (ts162851c8c88d).
- Run: docker sandbox, `python -m unittest -v test_ini_reader.py`.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_backslash_other_kept_in_quotes | passed |
| test_blank_and_comment_lines_skipped | passed |
| test_bool_false_words | passed |
| test_bool_invalid_error | passed |
| test_bool_true_words | passed |
| test_bracket_without_close_error | passed |
| test_circular_reference_error | passed |
| test_duplicate_key_error | passed |
| test_duplicate_section_error | passed |
| test_empty_key_error | passed |
| test_empty_section_name_error | passed |
| test_escaped_closing_quote_unclosed_error | passed |
| test_example_from_request | passed |
| test_ini_error_is_value_error | passed |
| test_int_invalid_value_error | passed |
| test_int_value | passed |
| test_key_before_section_error | passed |
| test_key_lowercased_value_kept | passed |
| test_line_without_equals_error | passed |
| test_list_empty_value | passed |
| test_list_split_stripped_nonempty | passed |
| test_missing_key_reference_error | passed |
| test_missing_reference_line_is_referencing_line | passed |
| test_missing_section_key_error | passed |
| test_missing_section_reference_error | passed |
| test_parse_error_carries_line | passed |
| test_quoted_escapes | passed |
| test_quoted_value_unwrapped_keeps_spaces | passed |
| test_reference_chain_and_forward | passed |
| test_reference_in_quoted_value | passed |
| test_reference_other_section | passed |
| test_reference_same_section | passed |
| test_reference_split_at_first_dot | passed |
| test_same_key_in_different_sections_ok | passed |
| test_section_name_stripped | passed |
| test_sections_and_keys | passed |
| test_self_reference_error | passed |
| test_split_at_first_equals | passed |
| test_unclosed_quote_error | passed |
| test_unknown_kind_error | passed |
| test_whitespace_ignored | passed |

Run them locally from this folder: `python -m unittest -v test_ini_reader.py`.
