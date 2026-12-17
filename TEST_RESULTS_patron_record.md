# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_patron_record.py`, the acceptance suite the task owner approved before any code was written (ts0e1aa552d424).
- Run: docker sandbox, `python -m unittest -v test_patron_record.py`.
- Result: 47 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_attributes_and_equality | passed |
| test_blank_name_rejected | passed |
| test_dump_empty_repo_is_empty_string | passed |
| test_dump_line_format_and_no_trailing_newline | passed |
| test_export_returns_dump_text | passed |
| test_id_one_accepted | passed |
| test_id_zero_and_negative_rejected | passed |
| test_import_empty_text_empties_repo | passed |
| test_import_invalid_text_leaves_repo_unchanged | passed |
| test_import_replaces_contents | passed |
| test_import_trailing_newline_rejected_and_repo_unchanged | passed |
| test_load_blank_line_rejected | passed |
| test_load_duplicate_id_rejected | passed |
| test_load_empty_string_gives_empty_repo | passed |
| test_load_invalid_record_rejected | passed |
| test_load_non_integer_id_rejected | passed |
| test_load_reads_dump_output_back | passed |
| test_load_wrong_field_count_rejected | passed |
| test_name_with_newline_rejected | passed |
| test_name_with_pipe_rejected | passed |
| test_phone_digits_without_plus_accepted | passed |
| test_phone_fifteen_digits_accepted | passed |
| test_phone_malformed_rejected | passed |
| test_phone_plus_and_seven_digits_accepted | passed |
| test_phone_six_digits_rejected | passed |
| test_phone_sixteen_digits_rejected | passed |
| test_register_duplicate_phone_rejected | passed |
| test_register_first_id_is_one | passed |
| test_register_id_is_max_plus_one_and_stored | passed |
| test_rename_invalid_name_raises_value_error | passed |
| test_rename_missing_id_checked_before_name | passed |
| test_rename_missing_id_raises_key_error | passed |
| test_rename_returns_and_stores_new_name | passed |
| test_repo_add_duplicate_id_rejected | passed |
| test_repo_add_then_get | passed |
| test_repo_all_ordered_by_id | passed |
| test_repo_get_missing_raises_key_error | passed |
| test_repo_remove_deletes_contact | passed |
| test_repo_remove_missing_raises_key_error | passed |
| test_repo_update_missing_raises_key_error | passed |
| test_repo_update_replaces_contact | passed |
| test_search_case_insensitive_prefix_sorted_by_name_then_id | passed |
| test_search_empty_prefix_returns_all_sorted | passed |
| test_search_no_match_returns_empty_list | passed |
| test_search_uses_casefold | passed |
| test_service_keeps_repo_attribute | passed |
| test_single_char_and_inner_space_name_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_patron_record.py`.
