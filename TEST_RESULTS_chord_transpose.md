# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_chord_transpose.py`, the acceptance suite the task owner approved before any code was written (tsf40e3974f506).
- Run: docker sandbox, `python -m unittest -v test_chord_transpose.py`.
- Result: 40 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_bare_chord_word_counts | passed |
| test_bare_chord_words_counted | passed |
| test_bare_chord_words_unchanged | passed |
| test_bass_in_capo | passed |
| test_bass_included | passed |
| test_bass_is_shifted | passed |
| test_bass_with_flat_root_and_bass | passed |
| test_bracket_with_extra_text_unchanged | passed |
| test_bracketed_chords_in_order | passed |
| test_bracketed_chords_translated | passed |
| test_duplicates_removed_keeping_first | passed |
| test_empty_text_all_positions | passed |
| test_empty_text_gives_empty_list | passed |
| test_empty_text_returns_empty | passed |
| test_every_chord_must_fit | passed |
| test_example_d_slash_f_sharp | passed |
| test_extra_notes_shifted | passed |
| test_extra_notes_spelling | passed |
| test_flat_spelling_table | passed |
| test_flats_option_shifts | passed |
| test_invalid_chords_raise_value_error | passed |
| test_invalid_easy_raises_value_error | passed |
| test_line_breaks_kept | passed |
| test_negative_shifts | passed |
| test_non_chord_brackets_unchanged | passed |
| test_non_chords_ignored | passed |
| test_shape_is_transposed_down | passed |
| test_sharp_spelling_table | passed |
| test_sheet_flats_option | passed |
| test_sheet_negative_and_zero_shift | passed |
| test_shift_wraps_around_octave | passed |
| test_shifts_of_twelve_or_more | passed |
| test_single_chord_positions | passed |
| test_sound_comparison_both_ways | passed |
| test_spaced_or_lowercase_brackets_unchanged | passed |
| test_spelling_kept_distinct | passed |
| test_text_without_chords_all_positions | passed |
| test_type_is_kept | passed |
| test_type_must_match | passed |
| test_zero_shift_respells_flat_root | passed |

Run them locally from this folder: `python -m unittest -v test_chord_transpose.py`.
