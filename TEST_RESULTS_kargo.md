# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kargo.py`, the acceptance suite the task owner approved before any code was written (tse9564527b663).
- Run: docker sandbox, `python -m unittest -v test_kargo.py`.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ascii_city_names_rejected | passed |
| test_base_fee_per_region | passed |
| test_cli_comma_decimal_separator | passed |
| test_cli_desi_display_two_decimals | passed |
| test_cli_ekspres_suffix | passed |
| test_cli_errors_go_to_error_stream | passed |
| test_cli_exactly_30kg_ok | passed |
| test_cli_heavy_package | passed |
| test_cli_inf_weight_too_heavy | passed |
| test_cli_invalid_number | passed |
| test_cli_missing_argument | passed |
| test_cli_success_lines | passed |
| test_cli_unknown_city | passed |
| test_cli_zero_or_negative | passed |
| test_desi_drives_price | passed |
| test_desi_formula | passed |
| test_desi_property_value | passed |
| test_desi_rounded_to_two_decimals | passed |
| test_ekspres_adds_half | passed |
| test_ekspres_default_is_false | passed |
| test_exactly_30kg_allowed | passed |
| test_extra_kg_boundaries | passed |
| test_extra_kg_region_rates | passed |
| test_inf_weight_rejected | passed |
| test_invalid_region_rejected | passed |
| test_over_30kg_rejected | passed |
| test_paket_inf_is_valid_number | passed |
| test_paket_non_number_rejected | passed |
| test_paket_zero_or_negative_rejected | passed |
| test_region_one_cities | passed |
| test_region_three_cities | passed |
| test_region_two_cities | passed |
| test_surrounding_spaces_ignored | passed |
| test_turkish_case_insensitive | passed |
| test_ucret_returns_int_kurus | passed |
| test_ucretli_agirlik_desi_larger | passed |
| test_ucretli_agirlik_property_takes_weight_when_larger | passed |
| test_ucretli_agirlik_weight_larger | passed |
| test_unknown_city_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_kargo.py`.
