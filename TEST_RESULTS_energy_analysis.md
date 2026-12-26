# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_energy_analysis.py`, the acceptance suite the task owner approved before any code was written (tsbbf6d1a48494).
- Run: docker sandbox, `python -m unittest -v test_energy_analysis.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_anomaly_triggers_message | passed |
| test_baseline_is_same_hour_not_overall | passed |
| test_exactly_1_5_times_is_not_anomaly | passed |
| test_flat_history_has_no_anomaly | passed |
| test_flat_no_anomaly_gives_no_messages | passed |
| test_horizon_one_gives_one_value | passed |
| test_hour_without_other_days_not_reported | passed |
| test_just_above_1_5_is_anomaly | passed |
| test_length_equals_horizon | passed |
| test_messages_are_strings | passed |
| test_pattern_wraps_after_24_hours | passed |
| test_peak_hour_triggers_message | passed |
| test_same_hour_average | passed |
| test_spike_detected | passed |
| test_starts_at_hour_after_history | passed |
| test_two_spikes_sorted_indices | passed |

Run them locally from this folder: `python -m unittest -v test_energy_analysis.py`.
