# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_link_service.py`, the acceptance suite the task owner approved before any code was written (tscc5e60dd3e45).
- Run: docker sandbox, `python -m unittest -v test_link_service.py`.
- Result: 106 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_api_410_does_not_count | passed |
| test_api_disable_other_methods_404 | passed |
| test_api_disable_returns_200 | passed |
| test_api_disable_unknown_404 | passed |
| test_api_disabled_get_410 | passed |
| test_api_disabled_get_does_not_count | passed |
| test_api_disabled_precedes_exhausted | passed |
| test_api_enable_returns_200 | passed |
| test_api_enable_unknown_404 | passed |
| test_api_get_exhausted_410 | passed |
| test_api_get_last_allowed_302 | passed |
| test_api_post_invalid_max_hits_400 | passed |
| test_api_post_max_hits_201 | passed |
| test_api_post_max_hits_null_is_unlimited | passed |
| test_api_reset_renews_allowance | passed |
| test_api_stats_remaining_for_limited | passed |
| test_api_stats_unlimited_keys_unchanged | passed |
| test_auto_code_sequence | passed |
| test_auto_code_skips_used | passed |
| test_code_digits_accepted | passed |
| test_code_length_12_accepted | passed |
| test_code_length_13_rejected | passed |
| test_code_length_2_rejected | passed |
| test_code_length_3_accepted | passed |
| test_code_symbol_or_space_rejected | passed |
| test_code_uppercase_rejected | passed |
| test_delete_200_returns_deleted_code | passed |
| test_delete_recreate_starts_enabled | passed |
| test_delete_removes_code | passed |
| test_delete_then_unlimited_recreate | passed |
| test_delete_unknown_404 | passed |
| test_delete_unknown_keyerror | passed |
| test_disable_affects_only_that_code | passed |
| test_disable_keeps_url_and_code | passed |
| test_disable_unknown_keyerror | passed |
| test_disabled_limited_link_keeps_remaining | passed |
| test_disabled_refused_resolve_does_not_count | passed |
| test_disabled_resolve_raises_valueerror | passed |
| test_duplicate_code_rejected | passed |
| test_enable_restores_resolve | passed |
| test_enable_unknown_keyerror | passed |
| test_error_body_has_error_text | passed |
| test_exhausted_resolve_does_not_count | passed |
| test_get_redirects_and_counts_hit | passed |
| test_get_unknown_404 | passed |
| test_hits_starts_at_zero_and_is_read_only | passed |
| test_hits_unknown_keyerror | passed |
| test_http_url_accepted | passed |
| test_https_url_accepted | passed |
| test_is_disabled_states | passed |
| test_is_disabled_unknown_keyerror | passed |
| test_limited_link_opens_exactly_max_hits | passed |
| test_linkexhausted_is_exception_class | passed |
| test_max_hits_applies_per_code | passed |
| test_max_hits_invalid_creates_no_link | passed |
| test_max_hits_invalid_rejected | passed |
| test_max_hits_none_is_unlimited | passed |
| test_max_hits_omitted_is_unlimited | passed |
| test_max_hits_one_allows_single_open | passed |
| test_max_hits_positive_int_accepted | passed |
| test_method_case_sensitive_404 | passed |
| test_patch_invalid_url_400 | passed |
| test_patch_keeps_hits | passed |
| test_patch_missing_url_400 | passed |
| test_patch_non_object_body_400 | passed |
| test_patch_unknown_404_before_body | passed |
| test_patch_updates_link | passed |
| test_post_duplicate_code_400 | passed |
| test_post_invalid_code_400 | passed |
| test_post_invalid_url_400 | passed |
| test_post_missing_url_400 | passed |
| test_post_no_body_400 | passed |
| test_post_valid_returns_201 | passed |
| test_post_with_code_returns_201_and_code | passed |
| test_remaining_counts_down | passed |
| test_remaining_does_not_change_hits | passed |
| test_remaining_unknown_keyerror | passed |
| test_reset_hits_leaves_other_codes | passed |
| test_reset_hits_renews_allowance | passed |
| test_reset_hits_returns_previous_and_zeroes | passed |
| test_reset_hits_unknown_keyerror | passed |
| test_reset_hits_zero_count_returns_zero | passed |
| test_reset_other_methods_404 | passed |
| test_reset_returns_previous | passed |
| test_reset_unknown_404 | passed |
| test_reset_zero_previous | passed |
| test_resolve_returns_url_and_counts | passed |
| test_resolve_unknown_keyerror | passed |
| test_shorten_returns_stored_code | passed |
| test_stats_body_has_exact_keys | passed |
| test_stats_does_not_count_hit | passed |
| test_stats_returns_url_and_hits | passed |
| test_stats_unknown_404 | passed |
| test_top_empty_service | passed |
| test_top_limits_to_n | passed |
| test_top_n_equal_to_count | passed |
| test_top_orders_by_hits_then_code | passed |
| test_top_rejects_non_positive_or_string | passed |
| test_top_returns_all_when_fewer_than_n | passed |
| test_unknown_route_404 | passed |
| test_update_url_changes_target | passed |
| test_update_url_invalid_keeps_old | passed |
| test_update_url_keeps_hits | passed |
| test_update_url_unknown_code_checked_first | passed |
| test_update_url_unknown_keyerror | passed |
| test_url_without_scheme_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_link_service.py`.
