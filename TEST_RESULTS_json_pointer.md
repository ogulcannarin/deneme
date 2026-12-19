# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_json_pointer.py`, the acceptance suite the task owner approved before any code was written (tsbdede2e3a5d5).
- Run: docker sandbox, `python -m unittest -v test_json_pointer.py`.
- Result: 53 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_append_in_nested_list | passed |
| test_container_comes_before_children | passed |
| test_creates_dict_key | passed |
| test_dash_appends_to_list | passed |
| test_dash_is_index_error | passed |
| test_dash_token_in_resolve_is_index_error | passed |
| test_depth_first_order | passed |
| test_dict_keys_in_insertion_order | passed |
| test_empty_pointer_is_value_error | passed |
| test_empty_pointer_returns_value | passed |
| test_empty_pointer_returns_whole_document | passed |
| test_escaped_key_is_created | passed |
| test_every_pointer_resolves | passed |
| test_falsy_stored_value_is_returned | passed |
| test_index_beyond_length_is_index_error | passed |
| test_index_equal_to_length_is_index_error | passed |
| test_index_equal_to_length_is_index_error | passed |
| test_index_zero_is_allowed | passed |
| test_input_is_not_changed | passed |
| test_input_is_not_changed | passed |
| test_invalid_pointer_syntax_is_value_error | passed |
| test_invalid_tilde_escape_is_value_error | passed |
| test_keys_escape_tilde_and_slash | passed |
| test_last_index_in_range_is_allowed | passed |
| test_leading_zero_index_is_index_error | passed |
| test_list_index_out_of_range_is_index_error | passed |
| test_list_items_in_index_order | passed |
| test_list_items_shift_left | passed |
| test_missing_dict_key_is_key_error | passed |
| test_missing_dict_key_is_key_error | passed |
| test_missing_intermediate_key_is_key_error | passed |
| test_missing_parent_key_is_key_error | passed |
| test_non_decimal_list_token_is_index_error | passed |
| test_pointer_without_leading_slash_is_value_error | passed |
| test_removes_dict_key | passed |
| test_removes_last_list_item | passed |
| test_replaces_dict_key | passed |
| test_replaces_list_index | passed |
| test_request_example | passed |
| test_request_example_resolves | passed |
| test_resolve_dict_keys | passed |
| test_resolve_list_index | passed |
| test_scalar_and_empty_documents_give_empty_list | passed |
| test_scalar_root_with_nonempty_pointer_is_key_error | passed |
| test_stepping_into_null_is_key_error | passed |
| test_stepping_into_scalar_is_key_error | passed |
| test_stepping_into_scalar_is_key_error | passed |
| test_stepping_into_scalar_is_key_error | passed |
| test_syntax_checked_before_navigation | passed |
| test_tilde01_decodes_to_tilde_then_one | passed |
| test_tilde0_decodes_to_tilde | passed |
| test_tilde1_decodes_to_slash | passed |
| test_tilde_at_end_is_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_json_pointer.py`.
