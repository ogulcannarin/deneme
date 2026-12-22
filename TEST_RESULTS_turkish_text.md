# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_turkish_text.py`, the acceptance suite the task owner approved before any code was written (ts3ca4ff8c1bc0).
- Run: docker sandbox, `python -m unittest -v test_turkish_text.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python transliterate.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_converted_text_written_to_target | passed |
| test_empty_text_gives_empty_text | passed |
| test_every_occurrence_is_replaced | passed |
| test_existing_target_is_overwritten | passed |
| test_lowercase_turkish_letters_map_to_ascii | passed |
| test_mixed_sentence_converted_and_others_kept | passed |
| test_non_listed_accented_letters_unchanged | passed |
| test_other_characters_unchanged | passed |
| test_program_converts_file_and_keeps_result | passed |
| test_program_keeps_converted_file_for_later_start | passed |
| test_program_overwrites_existing_target | passed |
| test_program_uppercase_letters_converted | passed |
| test_program_with_missing_argument_exits_2 | passed |
| test_source_file_not_changed | passed |
| test_uppercase_turkish_letters_map_to_ascii | passed |
| test_utf8_encoding_for_both_files | passed |

Run them locally from this folder: `python -m unittest -v test_turkish_text.py`.
