# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_isbn_check.py`, the acceptance suite the task owner approved before any code was written (ts3fbee777addb).
- Run: docker sandbox, `python -m unittest -v test_isbn_check.py`.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_12_hane_gecersiz | passed |
| test_14_hane_gecersiz | passed |
| test_arapca_rakam_gecersiz | passed |
| test_ardisik_tireler_yok_sayilir | passed |
| test_bos_metin_gecersiz | passed |
| test_bosluk_iceren_kod_gecersiz | passed |
| test_donusum_13_hane_gecerli | passed |
| test_donusum_ornek | passed |
| test_donusum_sifir_saglama | passed |
| test_donusum_tireli_girdi | passed |
| test_donusum_x_ile | passed |
| test_gecerli_isbn10_kabul | passed |
| test_gecersiz_isbn10_donusum_valueerror | passed |
| test_harf_iceren_kod_gecersiz | passed |
| test_hata_firlatmaz | passed |
| test_hepsi_sifir_gecerli | passed |
| test_ikinci_gecerli_kod | passed |
| test_isbn10_arapca_rakam_red | passed |
| test_isbn10_bos_metin_red | passed |
| test_isbn10_harf_bosluk_red | passed |
| test_isbn10_uzunluk_red | passed |
| test_isbn13_girdi_isbn10_red | passed |
| test_kurtarma_duz_13_hane | passed |
| test_kurtarma_gecerli_sonuc | passed |
| test_kurtarma_her_konumda_tire | passed |
| test_kurtarma_ilk_hane | passed |
| test_kurtarma_orta_hane | passed |
| test_kurtarma_sifir_hane | passed |
| test_kurtarma_son_hane | passed |
| test_kurtarma_tireli_girdi | passed |
| test_sadece_tire_gecersiz | passed |
| test_son_hane_x_kabul | passed |
| test_soru_isareti_gecersiz | passed |
| test_str_olmayan_girdi_false | passed |
| test_tek_hane_degisimi_gecersiz | passed |
| test_tire_konumu_isbn10 | passed |
| test_tire_konumu_yok_sayilir | passed |
| test_tireli_gecerli_kod | passed |
| test_tiresiz_gecerli_kod | passed |
| test_tiresiz_isbn10_kabul | passed |
| test_x_son_olmayan_konum_red | passed |
| test_x_yanlis_saglama_red | passed |
| test_yanlis_saglama_basamagi_red | passed |
| test_yanlis_saglama_hanesi | passed |

Run them locally from this folder: `python -m unittest -v test_isbn_check.py`.
