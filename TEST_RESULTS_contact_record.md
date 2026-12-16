# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_contact_record.py`, the acceptance suite the task owner approved before any code was written (ts3e8d76a0d38b).
- Run: docker sandbox, `python -m unittest -v test_contact_record.py`.
- Result: 51 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_id_rejected | passed |
| test_add_then_get | passed |
| test_all_sorted_by_id | passed |
| test_contact_attributes | passed |
| test_contact_blank_name_rejected | passed |
| test_contact_equal_fields | passed |
| test_contact_id_one_accepted | passed |
| test_contact_id_zero_rejected | passed |
| test_contact_name_valid_accepted | passed |
| test_contact_name_with_newline_rejected | passed |
| test_contact_name_with_pipe_rejected | passed |
| test_delete_missing_key_error | passed |
| test_delete_removes_record | passed |
| test_dump_empty_repo | passed |
| test_dump_line_format | passed |
| test_export_equals_dump | passed |
| test_get_missing_key_error | passed |
| test_import_empty_text_clears_repo | passed |
| test_import_invalid_leaves_repo_unchanged | passed |
| test_import_keeps_same_repo_object | passed |
| test_import_replaces_contents | passed |
| test_load_empty_string | passed |
| test_load_invalid_record | passed |
| test_load_non_integer_id | passed |
| test_load_repeated_id | passed |
| test_load_round_trip | passed |
| test_load_wrong_field_count | passed |
| test_phone_double_plus_rejected | passed |
| test_phone_fifteen_digits_accepted | passed |
| test_phone_inner_space_rejected | passed |
| test_phone_leading_plus_accepted | passed |
| test_phone_letters_rejected | passed |
| test_phone_seven_digits_accepted | passed |
| test_phone_six_digits_rejected | passed |
| test_phone_sixteen_digits_rejected | passed |
| test_register_duplicate_phone_rejected | passed |
| test_register_empty_repo_gets_id_one | passed |
| test_register_invalid_name_rejected | passed |
| test_register_invalid_phone_rejected | passed |
| test_register_next_id_after_largest | passed |
| test_register_stores_contact | passed |
| test_rename_invalid_name_value_error | passed |
| test_rename_missing_id_key_error | passed |
| test_rename_returns_and_stores | passed |
| test_search_no_match_empty_list | passed |
| test_search_ordering_casefold | passed |
| test_search_prefix_case_insensitive | passed |
| test_search_tie_broken_by_id | passed |
| test_service_keeps_repo | passed |
| test_update_missing_key_error | passed |
| test_update_replaces_record | passed |

Run them locally from this folder: `python -m unittest -v test_contact_record.py`.
