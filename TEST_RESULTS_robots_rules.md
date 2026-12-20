# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_robots_rules.py`, the acceptance suite the task owner approved before any code was written (tsaa130bace1a9).
- Run: docker sandbox, `python -m unittest -v test_robots_rules.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_agent_match_case_insensitive | passed |
| test_agent_name_not_prefix_no_match | passed |
| test_agent_name_prefix_match | passed |
| test_comment_runs_to_end_of_line | passed |
| test_consecutive_user_agent_lines_share_group | passed |
| test_crawl_delay_before_first_user_agent_ignored | passed |
| test_crawl_delay_decimal | passed |
| test_crawl_delay_first_valid_across_merged_groups | passed |
| test_crawl_delay_from_star_group_fallback | passed |
| test_crawl_delay_integer | passed |
| test_crawl_delay_invalid_skipped | passed |
| test_crawl_delay_later_valid_after_invalid | passed |
| test_crawl_delay_negative_skipped | passed |
| test_crawl_delay_none_without_delay | passed |
| test_crawl_delay_not_from_unselected_group | passed |
| test_crawl_delay_zero | passed |
| test_dollar_requires_end_of_path | passed |
| test_empty_file_allows_everything | passed |
| test_empty_value_has_no_effect | passed |
| test_example_shop_rules | passed |
| test_field_names_case_insensitive | passed |
| test_line_without_colon_keeps_group | passed |
| test_longer_allow_beats_shorter_disallow_any_order | passed |
| test_longest_matching_name_selected | passed |
| test_longest_value_wins | passed |
| test_no_matching_rule_allows | passed |
| test_no_star_no_named_allows_all | passed |
| test_parse_returns_rules_object | passed |
| test_rule_matches_from_start_of_path | passed |
| test_rules_before_first_user_agent_ignored | passed |
| test_same_name_groups_merged | passed |
| test_sitemap_before_any_user_agent | passed |
| test_sitemaps_file_order_any_group | passed |
| test_star_group_used_when_no_named_applies | passed |
| test_star_groups_merged | passed |
| test_star_rules_ignored_when_named_applies | passed |
| test_star_wildcard_matches_any_sequence | passed |
| test_tie_allow_wins | passed |
| test_unknown_field_keeps_group | passed |
| test_user_agent_after_crawl_delay_starts_new_group | passed |
| test_user_agent_after_rule_starts_new_group | passed |
| test_whitespace_around_colon_and_line | passed |

Run them locally from this folder: `python -m unittest -v test_robots_rules.py`.
