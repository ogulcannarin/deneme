# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_clinic.py`, the acceptance suite the task owner approved before any code was written (ts949836ab347c).
- Run: docker sandbox, `python -m unittest -v test_clinic.py`.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python klinik.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_animal_returns_distinct_int_ids | passed |
| test_book_back_to_back_allowed | passed |
| test_book_different_vets_do_not_conflict | passed |
| test_book_one_minute_inside_end_refused | passed |
| test_book_overlapping_same_vet_refused | passed |
| test_book_range_containing_existing_refused | passed |
| test_book_returns_int_id | passed |
| test_next_vaccine_dog_uses_species_table | passed |
| test_next_vaccine_eleven_months_uses_first_band | passed |
| test_next_vaccine_exactly_twelve_months_uses_second_band | passed |
| test_next_vaccine_one_day_under_twelve_months_uses_first_band | passed |
| test_next_vaccine_uses_latest_vaccination_date | passed |
| test_overdue_lists_in_id_order_and_skips_current | passed |
| test_overdue_lists_late_animal_with_owner_and_vaccine | passed |
| test_overdue_not_listed_when_due_after_reference | passed |
| test_overdue_not_listed_when_due_on_reference_date | passed |
| test_program_keeps_animal_vaccine_and_exam_across_starts | passed |
| test_program_lists_overdue_with_owner_and_hides_current | passed |
| test_program_refuses_overlapping_booking | passed |
| test_program_shows_next_vaccine_date | passed |
| test_program_shows_no_overdue | passed |

Run them locally from this folder: `python -m unittest -v test_clinic.py`.
