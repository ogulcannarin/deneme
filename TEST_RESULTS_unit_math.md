# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_unit_math.py`, the acceptance suite the task owner approved before any code was written (tsd91a9fdf8885).
- Run: docker sandbox, `python -m unittest -v test_unit_math.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python converter_app.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_absolute_zero_in_celsius | passed |
| test_celsius_to_fahrenheit | passed |
| test_celsius_to_kelvin | passed |
| test_cm_to_m | passed |
| test_fahrenheit_to_celsius | passed |
| test_fahrenheit_to_celsius_reverse | passed |
| test_fahrenheit_to_kelvin | passed |
| test_feet_to_inches | passed |
| test_g_to_kg | passed |
| test_inch_to_cm | passed |
| test_kelvin_to_celsius | passed |
| test_kelvin_to_fahrenheit | passed |
| test_kg_to_g | passed |
| test_kg_to_pound | passed |
| test_km_to_m | passed |
| test_metre_to_feet | passed |
| test_mile_to_feet | passed |
| test_minus_40_is_same_in_c_and_f | passed |
| test_mm_to_m | passed |
| test_ounce_to_gram | passed |
| test_pound_to_ounce | passed |
| test_program_converts_celsius_to_fahrenheit | passed |
| test_program_converts_celsius_to_kelvin | passed |
| test_program_converts_kg_to_g | passed |
| test_program_converts_km_to_m | passed |
| test_program_feet_to_inches | passed |
| test_program_two_conversions_in_one_start | passed |
| test_same_length_unit_keeps_value | passed |
| test_same_temperature_unit_keeps_value | passed |
| test_same_weight_unit_keeps_value | passed |

Run them locally from this folder: `python -m unittest -v test_unit_math.py`.
