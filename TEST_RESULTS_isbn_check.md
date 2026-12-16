# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_isbn_check.py`, the acceptance suite the task owner approved before any code was written (tsbcb6dc893726).
- Run: docker sandbox, `python -m unittest -v test_isbn_check.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_12_hane_gecersiz | passed |
| test_14_hane_gecersiz | passed |
| test_arapca_rakam_gecersiz | passed |
| test_ardisik_tireler_yok_sayilir | passed |
| test_bos_metin_gecersiz | passed |
| test_bosluk_her_konumda_yok_sayilir | passed |
| test_bosluk_iceren_kod_gecersiz | passed |
| test_bosluk_ve_tire_birlikte_yok_sayilir | passed |
| test_check_digit_arapca_rakam_hata | passed |
| test_check_digit_bos_girdi_hata | passed |
| test_check_digit_dokuz_sonucu | passed |
| test_check_digit_harf_hata | passed |
| test_check_digit_kisa_girdi_hata | passed |
| test_check_digit_ornek | passed |
| test_check_digit_round_trip | passed |
| test_check_digit_sifir_sonucu | passed |
| test_check_digit_tam_sayi_doner | passed |
| test_check_digit_uzun_girdi_hata | passed |
| test_harf_iceren_kod_gecersiz | passed |
| test_hata_firlatmaz | passed |
| test_hepsi_sifir_gecerli | passed |
| test_ikinci_gecerli_kod | passed |
| test_sadece_tire_gecersiz | passed |
| test_str_olmayan_girdi_false | passed |
| test_tab_gecersiz | passed |
| test_tek_hane_degisimi_gecersiz | passed |
| test_tire_konumu_yok_sayilir | passed |
| test_tireli_gecerli_kod | passed |
| test_tiresiz_gecerli_kod | passed |
| test_yanlis_saglama_bosluklu_gecersiz | passed |
| test_yanlis_saglama_hanesi | passed |
| test_yeni_satir_gecersiz | passed |

Run them locally from this folder: `python -m unittest -v test_isbn_check.py`.
