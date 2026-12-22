# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_anagrams.py`, the acceptance suite the task owner approved before any code was written (tsdf20c8d235c6).
- Run: docker sandbox, `python -m unittest -v test_anagrams.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_apostrophe_counts_in_comparison | passed |
| test_basic_grouping | passed |
| test_case_insensitive_grouping | passed |
| test_different_letters_not_grouped | passed |
| test_empty_input_gives_empty_list | passed |
| test_groups_ordered_by_first_appearance_three_groups | passed |
| test_groups_ordered_by_first_word | passed |
| test_hyphen_counts_in_comparison | passed |
| test_no_anagrams_each_word_own_group | passed |
| test_original_casing_kept | passed |
| test_repeated_word_appears_again | passed |
| test_returns_list_of_lists | passed |
| test_same_letters_different_counts_not_grouped | passed |
| test_single_word_gives_one_group | passed |
| test_space_counts_in_comparison | passed |
| test_uppercase_and_lowercase_mixed_group_order | passed |
| test_words_inside_group_keep_input_order | passed |

Run them locally from this folder: `python -m unittest -v test_anagrams.py`.
