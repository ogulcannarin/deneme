# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_member_record.py`, the acceptance suite the task owner approved before any code was written (ts1b1e9246588f).
- Run: docker sandbox, `python -m unittest -v test_member_record.py`.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_id_rejected | passed |
| test_add_then_get_returns_member | passed |
| test_all_ordered_by_id | passed |
| test_attributes_stored | passed |
| test_blank_name_rejected | passed |
| test_dump_empty_repo_is_empty_string | passed |
| test_dump_format_exact | passed |
| test_equal_fields_compare_equal | passed |
| test_export_equals_repo_dump | passed |
| test_export_import_round_trip | passed |
| test_get_missing_raises_key_error | passed |
| test_id_one_accepted | passed |
| test_id_zero_rejected | passed |
| test_import_empty_text_clears_repo | passed |
| test_import_invalid_text_keeps_repo | passed |
| test_import_text_replaces_contents | passed |
| test_init_keeps_repo | passed |
| test_load_duplicate_id_rejected | passed |
| test_load_empty_string_gives_empty_repo | passed |
| test_load_invalid_record_rejected | passed |
| test_load_non_integer_id_rejected | passed |
| test_load_round_trip | passed |
| test_load_wrong_field_count_rejected | passed |
| test_name_with_line_end_rejected | passed |
| test_name_with_pipe_rejected | passed |
| test_negative_id_rejected | passed |
| test_phone_bad_format_rejected | passed |
| test_phone_length_limits_rejected | passed |
| test_phone_seven_and_fifteen_digits_accepted | passed |
| test_register_after_gap_from_single_member | passed |
| test_register_duplicate_phone_rejected | passed |
| test_register_first_gets_id_one | passed |
| test_register_invalid_name_rejected | passed |
| test_register_invalid_phone_rejected | passed |
| test_register_uses_max_id_plus_one | passed |
| test_rename_invalid_name_rejected | passed |
| test_rename_missing_raises_key_error | passed |
| test_rename_returns_and_stores_updated_member | passed |
| test_search_case_insensitive_prefix | passed |
| test_search_no_match_gives_empty_list | passed |
| test_search_prefix_must_match_start | passed |
| test_search_sorted_by_name_ignoring_case | passed |
| test_search_ties_sorted_by_id | passed |
| test_single_character_name_accepted | passed |
| test_update_missing_raises_key_error | passed |
| test_update_replaces_member | passed |

Run them locally from this folder: `python -m unittest -v test_member_record.py`.
