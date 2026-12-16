# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_isbn_check.py`, the acceptance suite the task owner approved before any code was written (ts1073615af61a).
- Run: docker sandbox, `python -m unittest -v test_isbn_check.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_12_hane_gecersiz | passed |
| test_14_hane_gecersiz | passed |
| test_arapca_rakam_gecersiz | passed |
| test_ardisik_tireler_yok_sayilir | passed |
| test_bos_metin_gecersiz | passed |
| test_bosluk_iceren_kod_gecersiz | passed |
| test_harf_iceren_kod_gecersiz | passed |
| test_hata_firlatmaz | passed |
| test_hepsi_sifir_gecerli | passed |
| test_ikinci_gecerli_kod | passed |
| test_sadece_tire_gecersiz | passed |
| test_str_olmayan_girdi_false | passed |
| test_tek_hane_degisimi_gecersiz | passed |
| test_tire_konumu_yok_sayilir | passed |
| test_tireli_gecerli_kod | passed |
| test_tiresiz_gecerli_kod | passed |
| test_yanlis_saglama_hanesi | passed |

Run them locally from this folder: `python -m unittest -v test_isbn_check.py`.
