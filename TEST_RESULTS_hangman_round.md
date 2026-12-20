# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hangman_round.py`, the acceptance suite the task owner approved before any code was written (ts415aec57e4a1).
- Run: docker sandbox, `python -m unittest -v test_hangman_round.py`.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_constructor_stores_word_and_lives | passed |
| test_correct_guess_keeps_lives | passed |
| test_correct_guess_returns_bool_true_object | passed |
| test_correct_guess_returns_true | passed |
| test_lives_decreases_on_wrong_guess | passed |
| test_lives_is_readable_without_parentheses | passed |
| test_masked_all_underscores_before_guesses | passed |
| test_masked_reveals_every_occurrence_of_guessed_letter | passed |
| test_masked_shows_k_t_p_pattern | passed |
| test_masked_wrong_guess_reveals_nothing | passed |
| test_new_game_starts_playing | passed |
| test_repeated_wrong_letter_takes_another_life | passed |
| test_single_life_wrong_guess_loses | passed |
| test_state_is_readable_without_parentheses | passed |
| test_state_lost_when_lives_reach_zero | passed |
| test_state_playing_mid_game | passed |
| test_state_won_when_all_letters_guessed | passed |
| test_state_won_with_last_life_still_left | passed |
| test_wrong_guess_returns_bool_false_object | passed |
| test_wrong_guess_returns_false | passed |
| test_wrong_guess_takes_exactly_one_life | passed |

Run them locally from this folder: `python -m unittest -v test_hangman_round.py`.
