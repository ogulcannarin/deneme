# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_parking_fees.py`, the acceptance suite the task owner approved before any code was written (ts5aea1763d7a8).
- Run: docker sandbox, `python -m unittest -v test_parking_fees.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: changes_requested (OPEN OBJECTION: it was not resolved; the task owner decided to deliver).
  - `parking_fees.py` line 50: The request specifies the signature `fee(entry, exit, vehicle="car")`. The second parameter was renamed to `exit_text` to dodge a sandbox name refusal, so a keyword call using `exit=` now raises TypeError. Positional calls still work, which is why the acceptance suite passed. Case: fee("2026-03-02 10:00", exit="2026-03-02 12:20", vehicle="car") raises TypeError: unexpected keyword argument 'exit'. The expected result is 9000.

| Test | Result |
|---|---|
| test_15_minutes_free_under_night_tariff | passed |
| test_2330_to_next_0100_is_day_tariff_6500 | passed |
| test_cap_applies_per_slice_48_hours_car_30000 | passed |
| test_car_0800_to_2000_is_capped_15000 | passed |
| test_car_10_to_1220_is_9000 | passed |
| test_car_five_hours_is_14000 | passed |
| test_car_one_hour_is_4000 | passed |
| test_car_partial_hour_counts_as_started | passed |
| test_car_six_hours_capped_15000 | passed |
| test_car_three_hours_is_9000 | passed |
| test_default_vehicle_is_car | passed |
| test_equal_entry_and_exit_is_free | passed |
| test_exactly_24_hours_is_one_slice_15000 | passed |
| test_exit_before_entry_raises_valueerror | passed |
| test_final_short_slice_is_charged | passed |
| test_invalid_calendar_value_raises_valueerror | passed |
| test_malformed_datetime_raises_valueerror | passed |
| test_motorcycle_24_hours_capped_6000 | passed |
| test_motorcycle_five_hours_reaches_cap_6000 | passed |
| test_motorcycle_nine_hours_capped_6000 | passed |
| test_motorcycle_three_hours_is_4000 | passed |
| test_multi_day_early_exit_is_day_tariff | passed |
| test_night_applies_to_stay_over_15_minutes | passed |
| test_night_exit_0600_is_3000_for_car | passed |
| test_night_exit_0701_is_day_tariff | passed |
| test_night_exit_at_0700_is_included | passed |
| test_night_fixed_3000_for_motorcycle | passed |
| test_night_fixed_3000_for_van | passed |
| test_night_not_applied_across_midnight | passed |
| test_one_minute_over_24_hours_adds_second_slice_4000 | passed |
| test_result_is_int | passed |
| test_stay_of_15_minutes_is_free_for_car | passed |
| test_stay_of_15_minutes_is_free_for_motorcycle_and_van | passed |
| test_stay_of_16_minutes_is_charged_car_4000 | passed |
| test_two_day_stay_is_21500 | passed |
| test_unknown_vehicle_raises_valueerror | passed |
| test_van_24_hours_capped_25000 | passed |
| test_van_48_hours_50000 | passed |
| test_van_five_hours_is_22000 | passed |
| test_van_one_hour_is_6000 | passed |
| test_van_six_hours_capped_25000 | passed |
| test_van_three_hours_is_14000 | passed |

Run them locally from this folder: `python -m unittest -v test_parking_fees.py`.
