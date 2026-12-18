# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_semver_range.py`, the acceptance suite the task owner approved before any code was written (tsf0287db71277).
- Run: docker sandbox, `python -m unittest -v test_semver_range.py`.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_alnum_identifiers_ascii_order | passed |
| test_alternatives_either_holds | passed |
| test_alternatives_in_max_satisfying | passed |
| test_build_metadata_dropped | passed |
| test_build_metadata_ignored | passed |
| test_caret_major_nonzero | passed |
| test_caret_zero_minor | passed |
| test_caret_zero_zero_patch | passed |
| test_comparators_all_must_hold | passed |
| test_compare_invalid_raises | passed |
| test_empty_prerelease_or_build_identifier_rejected | passed |
| test_equal_versions_zero | passed |
| test_equals_and_bare_exact | passed |
| test_greater_equal_and_greater | passed |
| test_highest_candidate_returned_as_given | passed |
| test_hyphens_allowed_in_identifiers | passed |
| test_invalid_range_raises | passed |
| test_invalid_range_raises_max | passed |
| test_invalid_version_argument_raises | passed |
| test_leading_zero_numeric_part_rejected | passed |
| test_leading_zero_numeric_prerelease_rejected | passed |
| test_less_equal_and_less | passed |
| test_malformed_core_rejected | passed |
| test_none_for_empty_list | passed |
| test_none_when_no_match | passed |
| test_numeric_core_compared_numerically | passed |
| test_numeric_lower_than_alnum | passed |
| test_numeric_ordering_not_textual | passed |
| test_numeric_prerelease_identifiers_numeric | passed |
| test_plain_triple | passed |
| test_prerelease_below_bound_rejected | passed |
| test_prerelease_candidate_chosen_with_matching_comparator | passed |
| test_prerelease_candidate_skipped_without_matching_comparator | passed |
| test_prerelease_caret_lower_bound | passed |
| test_prerelease_comparator_same_core_allows | passed |
| test_prerelease_lower_than_release | passed |
| test_prerelease_rule_not_applied_to_release | passed |
| test_prerelease_version_needs_matching_prerelease_comparator | passed |
| test_result_types | passed |
| test_shorter_prerelease_lower | passed |
| test_spec_precedence_chain | passed |
| test_tilde_bounds | passed |
| test_unsupported_text_rejected | passed |
| test_v_prefix_prerelease_and_build | passed |
| test_zero_numeric_identifier_and_alnum_with_leading_zero | passed |
| test_zero_parts_allowed | passed |

Run them locally from this folder: `python -m unittest -v test_semver_range.py`.
