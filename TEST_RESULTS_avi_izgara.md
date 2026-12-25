# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_avi_izgara.py`, the acceptance suite the task owner approved before any code was written (tsec1276d62be7).
- Run: docker sandbox, `python -m unittest -v test_avi_izgara.py`.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_asagi | passed |
| test_bos_kelime_valueerror | passed |
| test_bos_liste_valueerror | passed |
| test_bos_satir_valueerror | passed |
| test_bulunamayan_bos_liste | passed |
| test_buyuk_kucuk_harf | passed |
| test_coz_birden_fazla_kelime | passed |
| test_coz_bos_kelime_valueerror | passed |
| test_coz_bulunmayan_kelime_etkisiz | passed |
| test_coz_kelime_listesi_bos | passed |
| test_coz_tek_kelime | passed |
| test_farkli_uzunluk_valueerror | passed |
| test_harf_disari_indexerror | passed |
| test_harf_koordinat_sifirdan | passed |
| test_kalan_bos_kelime_valueerror | passed |
| test_kalan_bulunmayan_etkisiz | passed |
| test_kalan_diagonal_ve_birden_fazla | passed |
| test_kalan_hepsi_kapali_bos | passed |
| test_kalan_kelime_listesi_bos | passed |
| test_kalan_tek_kelime | passed |
| test_palindrom_iki_yon | passed |
| test_sag_asagi | passed |
| test_sag_yukari | passed |
| test_satir_ve_sutun_sayisi | passed |
| test_siralama_tam_liste | passed |
| test_sol_asagi | passed |
| test_sol_yukari | passed |
| test_sola_ters | passed |
| test_tek_harf_d_yonu | passed |
| test_yatay_saga | passed |
| test_yukari | passed |

Run them locally from this folder: `python -m unittest -v test_avi_izgara.py`.
