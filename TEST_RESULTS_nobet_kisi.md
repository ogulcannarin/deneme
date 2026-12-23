# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_nobet_kisi.py`, the acceptance suite the task owner approved before any code was written (ts32757d252f5b).
- Run: docker sandbox, `python -m unittest -v test_nobet_kisi.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ad_saklanir | passed |
| test_bos_ad_hatasi | passed |
| test_bos_kisiler_hata | passed |
| test_bos_plan_bos_metin | passed |
| test_en_az_nobet_secilir | passed |
| test_esitlikte_liste_sirasi | passed |
| test_fonksiyonlar_dogru_modullerde | passed |
| test_gun_kisaltmalari | passed |
| test_gun_sayisi_bir_kabul | passed |
| test_gun_sayisi_eksi_hata | passed |
| test_gun_sayisi_sifir_hata | passed |
| test_her_gun_tek_kayit | passed |
| test_hic_kimse_yoksa_none | passed |
| test_izinler_tekrarsiz_sirali_demet | passed |
| test_izinler_varsayilan_bos | passed |
| test_izinli_ve_onceki_gun_nobetci_secilemez | passed |
| test_kisi_adla_olusur | passed |
| test_metin_satir_bicimi | passed |
| test_metin_sonda_satir_sonu_yok | passed |
| test_musait_diger_gun_true | passed |
| test_musait_izin_gunu_false | passed |
| test_nobetci_yok_cizgi | passed |
| test_ozet_cumartesi_pazar_sayimi | passed |
| test_ozet_kisi_sirasi | passed |
| test_ozet_sifir_kisi | passed |
| test_ozet_toplam_hafta_sonu | passed |
| test_planla_sirali_gunler | passed |
| test_tekrarli_ad_hata | passed |
| test_yalniz_izin_secilemez_yapmaz | passed |
| test_yalniz_onceki_gun_nobeti_secilemez_yapmaz | passed |

Run them locally from this folder: `python -m unittest -v test_nobet_kisi.py`.
