# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_heceleme.py`, the acceptance suite the task owner approved before any code was written (tsff95da42a64c).
- Run: docker sandbox, `python -m unittest -v test_heceleme.py`.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_q1_first_part_plus_hyphen_at_width_three | passed |
| test_q1_hyphen_counts_toward_width | passed |
| test_q2_hyphenate_three_consonants_split_before_last | passed |
| test_q2_three_consonants_split_before_last | passed |
| test_q3_empty_word_raises_value_error | passed |
| test_q3_non_letter_raises_value_error | passed |
| test_q3_word_without_vowel_raises_value_error | passed |
| test_q4_hyphenate_case_no_fit | passed |
| test_q4_no_boundary_fits_returns_empty_first | passed |
| test_q5_hyphenate_keeps_case | passed |
| test_q5_keeps_letter_case | passed |
| test_q6_word_equal_to_width_is_not_split | passed |
| test_q6_word_wider_than_width_is_split | passed |
| test_q7_returns_list_of_strings | passed |
| test_r1_joined_syllables_give_word | passed |
| test_r1_single_syllable_word | passed |
| test_r1_syllables_in_order | passed |
| test_r2_adjacent_vowels_split | passed |
| test_r2_each_syllable_has_one_vowel | passed |
| test_r2_single_consonant_goes_to_next_syllable | passed |
| test_r2_two_consonants_are_split | passed |
| test_r3_fitting_word_returns_word_and_empty_rest | passed |
| test_r4_longest_fitting_first_part_is_chosen | passed |
| test_r4_rest_and_first_part_rebuild_word | passed |
| test_r4_split_only_at_syllable_boundary | passed |
| test_r5_hyphen_only_at_end_of_first_part | passed |
| test_r6_module_functions_work | passed |

Run them locally from this folder: `python -m unittest -v test_heceleme.py`.
