# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_numeral_convert.py`, the acceptance suite the task owner approved before any code was written (ts556d40c25d59).
- Run: docker sandbox, `python -m unittest -v test_numeral_convert.py`.
- Result: 9 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_aralik_disi_valueerror | passed |
| test_from_roman_bos_dize_valueerror | passed |
| test_from_roman_kanonik_olmayan_valueerror | passed |
| test_from_roman_kucuk_harf_valueerror | passed |
| test_from_roman_ornekler | passed |
| test_ornek_donusumler | passed |
| test_round_trip_tum_degerler | passed |
| test_to_roman_from_roman_geri_donus | passed |
| test_tum_aralik_kanonik | passed |

Run them locally from this folder: `python -m unittest -v test_numeral_convert.py`.
