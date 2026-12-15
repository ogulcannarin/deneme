# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_isbn13_rules.py`, the acceptance suite the task owner approved before any code was written (ts7e39e84a1822).
- Run: docker sandbox, `python -m unittest -v test_isbn13_rules.py`.
- Result: 11 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_12_hane_false | passed |
| test_14_hane_false | passed |
| test_bos_metin_false | passed |
| test_gecerli_tireli_kod_true | passed |
| test_gecerli_tiresiz_kod_true | passed |
| test_harf_iceren_false | passed |
| test_hata_firlatmaz | passed |
| test_sifir_kod_gecerli | passed |
| test_tire_her_konumda_yok_sayilir | passed |
| test_yalniz_tire_false | passed |
| test_yanlis_sagalama_false | passed |

Run them locally from this folder: `python -m unittest -v test_isbn13_rules.py`.
