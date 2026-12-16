# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_link_service.py`, the acceptance suite the task owner approved before any code was written (tsbe9447a46cdc).
- Run: docker sandbox, `python -m unittest -v test_link_service.py`.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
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
| test_delete_removes_code | passed |
| test_delete_unknown_404 | passed |
| test_delete_unknown_keyerror | passed |
| test_duplicate_code_rejected | passed |
| test_error_body_has_error_text | passed |
| test_get_redirects_and_counts_hit | passed |
| test_get_unknown_404 | passed |
| test_hits_starts_at_zero_and_is_read_only | passed |
| test_hits_unknown_keyerror | passed |
| test_http_url_accepted | passed |
| test_https_url_accepted | passed |
| test_method_case_sensitive_404 | passed |
| test_post_duplicate_code_400 | passed |
| test_post_invalid_code_400 | passed |
| test_post_invalid_url_400 | passed |
| test_post_missing_url_400 | passed |
| test_post_no_body_400 | passed |
| test_post_valid_returns_201 | passed |
| test_post_with_code_returns_201_and_code | passed |
| test_resolve_returns_url_and_counts | passed |
| test_resolve_unknown_keyerror | passed |
| test_shorten_returns_stored_code | passed |
| test_stats_body_has_exact_keys | passed |
| test_stats_does_not_count_hit | passed |
| test_stats_returns_url_and_hits | passed |
| test_stats_unknown_404 | passed |
| test_unknown_route_404 | passed |
| test_url_without_scheme_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_link_service.py`.
