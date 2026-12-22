# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_number_hint_core.py`, the acceptance suite the task owner approved before any code was written (ts8f51f17a5b2d).
- Run: docker sandbox, `python -m unittest -v test_number_hint_core.py`.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python hint_game_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_attempts_count_every_guess | passed |
| test_correct_guess_counts_as_attempt | passed |
| test_edge_values_one_and_hundred | passed |
| test_guess_above_gives_lower | passed |
| test_guess_below_gives_higher | passed |
| test_guess_equal_gives_correct | passed |
| test_new_game_has_zero_attempts | passed |
| test_new_secret_in_range | passed |
| test_program_congratulates_with_count | passed |
| test_program_ends_on_correct_guess | passed |
| test_program_says_higher_and_lower | passed |
| test_secret_stays_the_same | passed |

Run them locally from this folder: `python -m unittest -v test_number_hint_core.py`.
