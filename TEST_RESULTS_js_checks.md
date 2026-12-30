# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_js_checks.py`, the acceptance suite the task owner approved before any code was written (tsecef21ae3108).
- Run: docker sandbox, `python -m unittest -v test_js_checks.py`.
- Result: 94 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_additional_properties_false_each_extra | passed |
| test_additional_properties_schema_for_extras | passed |
| test_all_listed_keywords_compile_and_apply | passed |
| test_all_problems_reported | passed |
| test_allof_issues_added_directly | passed |
| test_allof_loop_rejected | passed |
| test_anyof_single_issue | passed |
| test_apply_defaults_900_levels | passed |
| test_bad_pattern_rejected | passed |
| test_bool_is_not_number | passed |
| test_bool_rejected_as_integer | passed |
| test_compile_keeps_input_and_is_independent | passed |
| test_contains_single_issue | passed |
| test_deep_900_validation | passed |
| test_default_added_for_missing | passed |
| test_default_applied_recursively | passed |
| test_default_objects_not_shared | passed |
| test_defaults_not_followed_through_anyof_oneof_not_if | passed |
| test_defaults_through_ref_allof_items_prefix | passed |
| test_dependent_required_trigger_absent | passed |
| test_dependent_required_trigger_present | passed |
| test_empty_any_of_rejected | passed |
| test_enum_and_const_equal_rule | passed |
| test_equal_detects_different_nested_values | passed |
| test_equal_ignores_key_order_nested | passed |
| test_equal_int_and_bool_differ | passed |
| test_equal_int_and_float | passed |
| test_escape_tilde_then_slash | passed |
| test_exclusive_bounds | passed |
| test_existing_value_kept | passed |
| test_external_ref_rejected | passed |
| test_false_schema_root_rule_false | passed |
| test_false_subschema_schema_path | passed |
| test_if_then_else_branches | passed |
| test_input_value_not_changed | passed |
| test_integer_type_accepts_integral_float | passed |
| test_integral_float_is_integer | passed |
| test_is_multiple_decimal_exact | passed |
| test_is_multiple_huge_float_by_half | passed |
| test_is_multiple_integers | passed |
| test_is_valid_false_on_issue | passed |
| test_issue_fields_positional | passed |
| test_issues_sorted | passed |
| test_items_after_prefix | passed |
| test_items_all_when_no_prefix | passed |
| test_join_empty_list | passed |
| test_join_escapes_and_formats_ints | passed |
| test_json_null_and_boolean_values | passed |
| test_keyword_ignores_other_types | passed |
| test_min_max_items_edges | passed |
| test_min_max_length_edges | passed |
| test_minimum_maximum_inclusive | passed |
| test_multiple_of_decimal_in_validate | passed |
| test_multiple_of_zero_and_negative_rejected | passed |
| test_negative_min_length_pointer | passed |
| test_nested_unknown_keyword_pointer | passed |
| test_not_single_issue | passed |
| test_number_type_accepts_integers | passed |
| test_oneof_none_and_many | passed |
| test_path_escapes_key | passed |
| test_pattern_search_anywhere | passed |
| test_pointer_error_is_value_error | passed |
| test_property_default_priority | passed |
| test_property_names_single_issue | passed |
| test_recursive_tree_compiles_and_validates | passed |
| test_recursive_tree_deep_path | passed |
| test_ref_schema_path_is_target | passed |
| test_ref_siblings_applied | passed |
| test_required_nested_object_path | passed |
| test_required_one_issue_per_missing_name | passed |
| test_resolve_dash_index_invalid | passed |
| test_resolve_descend_scalar_raises | passed |
| test_resolve_empty_pointer_whole_document | passed |
| test_resolve_index_out_of_range_raises | passed |
| test_resolve_index_zero_first_element | passed |
| test_resolve_leading_zero_index_invalid | passed |
| test_resolve_missing_key_raises | passed |
| test_resolve_nested_value | passed |
| test_resolve_unescapes_tokens | passed |
| test_resolve_without_leading_slash_raises | passed |
| test_same_issue_once | passed |
| test_schema_error_is_value_error | passed |
| test_self_ref_without_data_rejected | passed |
| test_string_length_code_points | passed |
| test_true_schema_accepts_everything | passed |
| test_type_issue_fields | passed |
| test_type_list_accepts_listed_names | passed |
| test_type_name_each_kind | passed |
| test_unique_items_equal_rule | passed |
| test_unknown_keyword_pointer | passed |
| test_unresolvable_ref_pointer | passed |
| test_valid_gives_empty_list | passed |
| test_wrong_type_keyword_value_rejected | passed |
| test_zero_min_length_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_js_checks.py`.
