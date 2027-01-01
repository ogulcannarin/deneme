# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_range_union.py`, the acceptance suite the task owner approved before any code was written (tsabc3b4a9d0ad).
- Run: docker sandbox, `python -m unittest -v test_range_union.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayri_araliklar_ayri_kalir | passed |
| test_baslangic_bitisten_buyukse_valueerror | passed |
| test_bitis_baslangictan_kucuk_ilk_sirada_hata | passed |
| test_bos_girdi_bos_liste | passed |
| test_derece_aralik_birlesir | passed |
| test_derece_aralik_gecerli | passed |
| test_gecersiz_aralik_herhangi_yerde_hata | passed |
| test_ic_ice_aralik_birlesir | passed |
| test_ortusen_araliklar_birlesir | passed |
| test_rastgele_sira_dogru_sonuc | passed |
| test_sonuc_baslangica_gore_artan | passed |
| test_sonuc_tuple_listesi | passed |
| test_tek_aralik_degismeden_doner | passed |
| test_toplam_ayri_araliklar_toplanir | passed |
| test_toplam_baslangic_bitisten_buyukse_valueerror | passed |
| test_toplam_bos_girdi_sifir | passed |
| test_toplam_derece_aralik_sifir | passed |
| test_toplam_gecersiz_aralik_sonda_valueerror | passed |
| test_toplam_ic_ice_aralik_tek_sayilir | passed |
| test_toplam_karisik_sira_birlesik_uzunluk | passed |
| test_toplam_ortusen_bir_kez_sayilir | passed |
| test_toplam_tek_aralik_uzunlugu | passed |
| test_toplam_uc_uca_bir_kez_sayilir | passed |
| test_uc_uca_araliklar_birlesir | passed |
| test_uc_uca_zincir_birlesir | passed |

Run them locally from this folder: `python -m unittest -v test_range_union.py`.
