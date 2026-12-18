# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_iso_duration.py`, the acceptance suite the task owner approved before any code was written (tsf855ab5e4395).
- Run: docker sandbox, `python -m unittest -v test_iso_duration.py`.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_format_canonical_components | passed |
| test_format_examples | passed |
| test_format_negative | passed |
| test_format_omits_zero_and_weeks | passed |
| test_format_parse_roundtrip | passed |
| test_format_t_only_when_time | passed |
| test_format_zero | passed |
| test_humanize_default_parts_is_two | passed |
| test_humanize_examples | passed |
| test_humanize_largest_units | passed |
| test_humanize_negative_rejected | passed |
| test_humanize_no_rounding | passed |
| test_humanize_parts_below_one_rejected | passed |
| test_humanize_parts_limit | passed |
| test_humanize_parts_one_accepted | passed |
| test_humanize_singular_and_plural | passed |
| test_humanize_zero | passed |
| test_parse_day_and_time_forms | passed |
| test_parse_negative_with_leading_minus | passed |
| test_parse_rejects_fraction | passed |
| test_parse_rejects_hour_minute_second_without_t | passed |
| test_parse_rejects_lowercase | passed |
| test_parse_rejects_no_component | passed |
| test_parse_rejects_out_of_order | passed |
| test_parse_rejects_repeated_component | passed |
| test_parse_rejects_spaces | passed |
| test_parse_rejects_t_without_component | passed |
| test_parse_rejects_unknown_letter | passed |
| test_parse_rejects_week_with_other | passed |
| test_parse_time_components_in_order | passed |
| test_parse_unit_values | passed |
| test_parse_week_form | passed |
| test_parse_zero_components_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_iso_duration.py`.
