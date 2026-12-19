# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bencode.py`, the acceptance suite the task owner approved before any code was written (tsdfc47e89ffc9).
- Run: docker sandbox, `python -m unittest -v test_bencode.py`.
- Result: 47 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_bencode_error_is_value_error | passed |
| test_dec_byte_strings | passed |
| test_dec_dict | passed |
| test_dec_duplicate_keys | passed |
| test_dec_int_values | passed |
| test_dec_invalid_integers | passed |
| test_dec_invalid_start_and_empty | passed |
| test_dec_large_int | passed |
| test_dec_length_leading_zero | passed |
| test_dec_lists | passed |
| test_dec_nested | passed |
| test_dec_non_string_key | passed |
| test_dec_odd_items | passed |
| test_dec_trailing_data | passed |
| test_dec_truncated | passed |
| test_dec_truncated_bytes | passed |
| test_dec_unsorted_keys | passed |
| test_enc_bool_rejected | passed |
| test_enc_bytes | passed |
| test_enc_dict_sorted | passed |
| test_enc_duplicate_keys | passed |
| test_enc_empty_containers | passed |
| test_enc_float_rejected | passed |
| test_enc_int_values | passed |
| test_enc_keys_byte_order | passed |
| test_enc_large_int | passed |
| test_enc_list_and_tuple | passed |
| test_enc_nested | passed |
| test_enc_non_str_bytes_key_rejected | passed |
| test_enc_none_rejected | passed |
| test_enc_other_type_rejected | passed |
| test_enc_str_utf8 | passed |
| test_prefix_bytes | passed |
| test_prefix_ignores_rest | passed |
| test_prefix_int | passed |
| test_prefix_invalid | passed |
| test_raw_empty_dict | passed |
| test_raw_exact_bytes | passed |
| test_raw_first_and_last | passed |
| test_raw_invalid_later_value | passed |
| test_raw_missing_key | passed |
| test_raw_nested_bytes | passed |
| test_raw_non_dict | passed |
| test_raw_trailing_bytes | passed |
| test_raw_truncated | passed |
| test_raw_unsorted_rejected | passed |
| test_request_example | passed |

Run them locally from this folder: `python -m unittest -v test_bencode.py`.
