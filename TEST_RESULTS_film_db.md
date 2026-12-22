# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_film_db.py`, the acceptance suite the task owner approved before any code was written (ts8950894dac28).
- Run: docker sandbox, `python -m unittest -v test_film_db.py`.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python film.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_bad_en_az_value_exit_2 | passed |
| test_blank_name_exit_2 | passed |
| test_duplicate_check_ignores_name_case | passed |
| test_duplicate_ekle_exit_2_keeps_record | passed |
| test_ekle_accepts_year_1888 | passed |
| test_ekle_accepts_year_2100 | passed |
| test_ekle_creates_tables_on_new_file | passed |
| test_ekle_duplicate_raises_valueerror | passed |
| test_ekle_empty_name_raises_valueerror | passed |
| test_ekle_multiword_name | passed |
| test_ekle_prints_eklendi | passed |
| test_ekle_stores_film_without_ratings | passed |
| test_ekle_whitespace_only_name_raises_valueerror | passed |
| test_ekle_year_1887_raises_valueerror | passed |
| test_ekle_year_2101_raises_valueerror | passed |
| test_failed_ekle_leaves_records_unchanged | passed |
| test_failed_puanla_leaves_records_unchanged | passed |
| test_film_kept_after_restart | passed |
| test_first_spelling_is_kept | passed |
| test_invalid_rating_checked_before_missing_film | passed |
| test_invalid_rating_exit_2_without_traceback | passed |
| test_invalid_year_exit_2_without_traceback | passed |
| test_liste_creates_database_then_keeps_ekle | passed |
| test_liste_empty_prints_film_yok | passed |
| test_liste_en_az_filters_low_films | passed |
| test_liste_en_az_hides_unrated_films | passed |
| test_liste_en_az_uses_unrounded_average | passed |
| test_liste_entry_shape | passed |
| test_liste_name_order_ignores_case | passed |
| test_liste_shows_rated_and_unrated_lines | passed |
| test_liste_sorted_by_average_descending | passed |
| test_liste_ties_by_name_then_year | passed |
| test_liste_unrated_films_last_by_name_then_year | passed |
| test_lookup_ignores_name_case | passed |
| test_many_ratings_are_counted | passed |
| test_ortalama_is_float | passed |
| test_ortalama_missing_film_raises_keyerror | passed |
| test_ortalama_none_when_unrated | passed |
| test_puanla_missing_film_exit_2 | passed |
| test_puanla_missing_film_raises_keyerror | passed |
| test_puanla_prints_new_average | passed |
| test_puanla_shows_first_spelling | passed |
| test_rating_eleven_raises_valueerror | passed |
| test_rating_fraction_raises_valueerror | passed |
| test_rating_limits_1_and_10_accepted | passed |
| test_rating_zero_raises_valueerror | passed |
| test_same_name_other_year_is_other_film | passed |
| test_sil_keeps_other_year | passed |
| test_sil_missing_film_exit_2 | passed |
| test_sil_missing_film_raises_keyerror | passed |
| test_sil_prints_silindi | passed |
| test_sil_removes_film_and_its_ratings | passed |
| test_sil_then_liste_shows_film_yok | passed |
| test_surrounding_spaces_are_removed | passed |
| test_two_ratings_give_mean | passed |

Run them locally from this folder: `python -m unittest -v test_film_db.py`.
