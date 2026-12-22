# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_phone_numbers.py`, the acceptance suite the task owner approved before any code was written (tse6498e5dedbf).
- Run: docker sandbox, `python -m unittest -v test_phone_numbers.py`.
- Result: 57 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_clean_list_accepts_all_valid_forms | passed |
| test_clean_list_all_invalid_gives_empty_valid | passed |
| test_clean_list_collects_invalid_as_given | passed |
| test_clean_list_empty_input | passed |
| test_clean_list_invalid_inputs_are_not_normalized | passed |
| test_clean_list_keeps_first_seen_order | passed |
| test_clean_list_keeps_repeated_invalid_inputs | passed |
| test_clean_list_mixed_order_of_valid_and_invalid | passed |
| test_clean_list_normalizes_valid_numbers | passed |
| test_clean_list_removes_duplicates_in_first_seen_order | passed |
| test_clean_list_repeated_invalid_not_in_valid | passed |
| test_clean_list_returns_tuple_of_two_lists | passed |
| test_display_all_invalid_cases_raise | passed |
| test_display_all_valid_cases | passed |
| test_display_example | passed |
| test_display_fourteen_digit_form | passed |
| test_display_groups_3_3_2_2 | passed |
| test_display_ignores_parentheses_and_hyphens | passed |
| test_display_landline_raises | passed |
| test_display_letter_raises | passed |
| test_display_national_form | passed |
| test_display_plus_in_middle_raises | passed |
| test_display_ten_digit_form | passed |
| test_normalize_all_invalid_cases_raise | passed |
| test_normalize_all_valid_cases | passed |
| test_normalize_double_plus_rejected | passed |
| test_normalize_eleven_digit_form | passed |
| test_normalize_eleven_digits_not_starting_with_zero_rejected | passed |
| test_normalize_empty_string_raises | passed |
| test_normalize_example_with_parentheses_and_hyphens | passed |
| test_normalize_fifteen_digits_rejected | passed |
| test_normalize_fourteen_digit_form | passed |
| test_normalize_fourteen_digit_form_with_hyphens | passed |
| test_normalize_ignores_dots | passed |
| test_normalize_ignores_parentheses_anywhere | passed |
| test_normalize_ignores_spaces_anywhere | passed |
| test_normalize_keeps_national_number | passed |
| test_normalize_landline_rejected | passed |
| test_normalize_letter_rejected | passed |
| test_normalize_national_number_starting_with_4_rejected | passed |
| test_normalize_national_number_starting_with_5_boundary | passed |
| test_normalize_national_number_starting_with_6_rejected | passed |
| test_normalize_nine_digits_rejected | passed |
| test_normalize_plus_after_parenthesis_rejected | passed |
| test_normalize_plus_in_middle_rejected | passed |
| test_normalize_plus_not_first_raw_character_rejected | passed |
| test_normalize_plus_only_raises | passed |
| test_normalize_plus_then_space_then_digits | passed |
| test_normalize_plus_twelve_digit_form | passed |
| test_normalize_plus_with_spaces_after_plus | passed |
| test_normalize_plus_with_ten_digits_rejected | passed |
| test_normalize_plus_zero_zero_ninety_rejected | passed |
| test_normalize_slash_rejected | passed |
| test_normalize_ten_digit_form | passed |
| test_normalize_thirteen_digits_rejected | passed |
| test_normalize_twelve_digit_form | passed |
| test_normalize_twelve_digits_not_starting_with_90_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_phone_numbers.py`.
