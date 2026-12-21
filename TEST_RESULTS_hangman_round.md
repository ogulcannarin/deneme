# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hangman_round.py`, the acceptance suite the task owner approved before any code was written (tseb9ab415aecd).
- Run: docker sandbox, `python -m unittest -v test_hangman_round.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_correct_guess_keeps_lives | passed |
| test_correct_guess_returns_true | passed |
| test_each_wrong_guess_takes_a_life | passed |
| test_lost_after_two_wrong_with_two_lives | passed |
| test_lost_when_lives_reach_zero | passed |
| test_masked_shows_all_occurrences | passed |
| test_masked_shows_guessed_letters | passed |
| test_new_game_has_given_lives_and_playing_state | passed |
| test_new_game_masks_every_letter | passed |
| test_one_life_left_is_still_playing | passed |
| test_state_stays_playing_while_letters_missing | passed |
| test_won_keeps_lives | passed |
| test_won_when_all_letters_guessed | passed |
| test_won_with_duplicate_letters | passed |
| test_wrong_guess_returns_false | passed |
| test_wrong_guess_reveals_nothing | passed |
| test_wrong_guess_takes_one_life | passed |

Run them locally from this folder: `python -m unittest -v test_hangman_round.py`.
