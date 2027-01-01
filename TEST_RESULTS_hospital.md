# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hospital.py`, the acceptance suite the task owner approved before any code was written (ts93ca857b00c4).
- Run: docker sandbox, `python -m unittest -v test_hospital.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_admit_gives_distinct_bed_ids | passed |
| test_admit_places_in_free_bed_of_ward_and_type | passed |
| test_discharge_marks_bed_cleaning | passed |
| test_discharged_bed_not_given_before_cleaning | passed |
| test_full_type_waits_without_fallback_to_other_type | passed |
| test_full_ward_does_not_use_other_ward_bed | passed |
| test_icu_waiting_list_most_severe_first | passed |
| test_mark_cleaned_admits_first_waiting_standard | passed |
| test_mark_cleaned_admits_most_severe_icu_waiting | passed |
| test_mark_cleaned_does_not_admit_other_type | passed |
| test_mark_cleaned_makes_bed_available | passed |
| test_non_icu_waiting_list_keeps_arrival_order | passed |
| test_occupancy_report_counts | passed |
| test_occupancy_report_keys | passed |
| test_transfer_moves_patient_to_free_bed | passed |
| test_transfer_old_bed_cleaning_until_marked | passed |
| test_transfer_refused_keeps_occupancy | passed |
| test_transfer_refused_returns_none_and_keeps_bed | passed |

Run them locally from this folder: `python -m unittest -v test_hospital.py`.
