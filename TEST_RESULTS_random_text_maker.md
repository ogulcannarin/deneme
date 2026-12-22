# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_random_text_maker.py`, the acceptance suite the task owner approved before any code was written (ts7032df8bfb7f).
- Run: docker sandbox, `python -m unittest -v test_random_text_maker.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python text_maker_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_digits_appear_when_on | passed |
| test_length_hundred_is_exact | passed |
| test_length_negative_rejected | passed |
| test_length_one_is_exact | passed |
| test_length_twenty_is_exact | passed |
| test_length_zero_rejected | passed |
| test_letters_only_when_extras_off | passed |
| test_letters_present_when_on | passed |
| test_no_digit_or_symbol_when_off | passed |
| test_only_letters_digits_punctuation | passed |
| test_program_negative_length_message | passed |
| test_program_shows_text_with_extras | passed |
| test_program_shows_text_without_extras | passed |
| test_program_text_length_message | passed |
| test_program_zero_length_message | passed |
| test_repeated_calls_differ | passed |
| test_symbols_appear_when_on | passed |

Run them locally from this folder: `python -m unittest -v test_random_text_maker.py`.
