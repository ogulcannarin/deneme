# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_dorm_placement.py`, the acceptance suite the task owner approved before any code was written (ts4ce23cbb1bab).
- Run: docker sandbox, `python -m unittest -v test_dorm_placement.py`.
- Result: 36 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_oda_hata | passed |
| test_ayni_sigara_aliskanligi_yerlesir | passed |
| test_ayrilan_bekleyen_ogrenci_hata | passed |
| test_ayrilan_bilinmeyen_ogrenci_hata | passed |
| test_ayrilan_yer_zincirle_dolar | passed |
| test_ayrilan_yere_bekleyen_ilk_gelen_girer | passed |
| test_ayrilan_yere_uyumsuz_bekleyen_atlanir | passed |
| test_ayrilan_yere_uyumsuz_bekleyen_gelmez | passed |
| test_bekleyen_ogrenci_yerini_once_alir | passed |
| test_bekleyen_yoksa_yer_bos_kalir | passed |
| test_bos_oda_her_ogrenciyi_kabul_eder | passed |
| test_degisiklik_sonrasi_eski_oda_bekleyenle_dolar | passed |
| test_kapasite_bir_kabul | passed |
| test_kapasite_dolunca_bekler | passed |
| test_kapasite_negatif_hata | passed |
| test_kapasite_sifir_hata | passed |
| test_kapasite_tam_sayi_degil_hata | passed |
| test_oda_degisikligi_bekleyen_ogrenci_hata | passed |
| test_oda_degisikligi_bilinmeyen_oda_hata | passed |
| test_oda_degisikligi_bilinmeyen_ogrenci_hata | passed |
| test_oda_degisikligi_dolu_odada_reddedilir | passed |
| test_oda_degisikligi_sigara_uyusmazliginda_reddedilir | passed |
| test_oda_degisikligi_uyku_uyusmazliginda_reddedilir | passed |
| test_oda_degisikligi_uyumlu_bos_odaya_verilir | passed |
| test_reddedilen_degisiklik_beklemez | passed |
| test_room_of_bilinmeyen_hata | passed |
| test_room_of_yerlesmis_ve_bekleyen | passed |
| test_sigara_uyusmazligi_yerlesmez | passed |
| test_tercih_engellemez | passed |
| test_tercih_odayi_siralar | passed |
| test_uyku_uyumu_yerlesir | passed |
| test_uyku_uyusmazligi_yerlesmez | passed |
| test_uyumluluk_tercihten_once_gelir | passed |
| test_uyumsuz_ogrenci_uyumlu_odaya_gider | passed |
| test_zaten_bekleyen_hata | passed |
| test_zaten_yerlesmis_hata | passed |

Run them locally from this folder: `python -m unittest -v test_dorm_placement.py`.
