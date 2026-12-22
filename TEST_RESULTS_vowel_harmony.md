# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_vowel_harmony.py`, the acceptance suite the task owner approved before any code was written (tsce04ca7face4).
- Run: docker sandbox, `python -m unittest -v test_vowel_harmony.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_back_and_front_difference_not_only_by_consonant | passed |
| test_back_and_front_mixed_is_false | passed |
| test_back_vowels_only_is_true | passed |
| test_back_vowels_repeated_is_true | passed |
| test_consonants_are_ignored | passed |
| test_each_back_vowel_alone_is_true | passed |
| test_each_front_vowel_alone_is_true | passed |
| test_front_vowels_only_is_true | passed |
| test_front_vowels_repeated_is_true | passed |
| test_mixed_dotless_and_dotted_i_is_false | passed |
| test_mixed_far_apart_vowels_is_false | passed |
| test_mixed_with_only_last_vowel_different_is_false | passed |
| test_module_exposes_follows_harmony | passed |
| test_single_vowel_word_is_true | passed |
| test_word_with_only_one_vowel_letter_is_true | passed |
| test_word_without_vowels_is_true | passed |

Run them locally from this folder: `python -m unittest -v test_vowel_harmony.py`.
