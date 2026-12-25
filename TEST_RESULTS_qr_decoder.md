# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_qr_decoder.py`, the acceptance suite the task owner approved before any code was written (ts5a4cbb46b0f0).
- Run: docker sandbox, `python -m unittest -v test_qr_decoder.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_alfanumerik_mod | passed |
| test_bayt_mod_iso_8859_1 | passed |
| test_bicim_bilgisi_tek_hata | passed |
| test_bos_matris | passed |
| test_cerceve_kenari_dolu | passed |
| test_dort_hata_duzeltme_seviyesi | passed |
| test_esit_olmayan_cerceve | passed |
| test_gecersiz_kenar_uzunlugu | passed |
| test_hata_duzeltme_kapasitesi_sinirinda | passed |
| test_info_anahtarlar | passed |
| test_info_cerceve_kabul | passed |
| test_info_gecersiz_girdi | passed |
| test_info_maske | passed |
| test_info_metin_ayni | passed |
| test_info_segment_birlesimi | passed |
| test_info_segment_yok | passed |
| test_info_segmentler_sirali | passed |
| test_info_seviye | passed |
| test_info_surum | passed |
| test_kalan_boyut_gecersiz | passed |
| test_kapasite_asiminda_hata | passed |
| test_kare_olmayan_matris | passed |
| test_koyu_1_acik_0 | passed |
| test_metin_tipi_ve_sayisal_mod | passed |
| test_satir_sirasi_ust_alt | passed |
| test_sayisal_artik_gruplar | passed |
| test_segmentler_sirali | passed |
| test_sekiz_maske_deseni | passed |
| test_sessiz_bolge_buyuk_cerceve | passed |
| test_sessiz_bolge_cerceve_atilir | passed |
| test_surum_1_ve_40 | passed |
| test_surum_siniri_disinda_kenar | passed |
| test_sutun_sirasi_sol_sag | passed |
| test_tamamen_sifir_matris | passed |

Run them locally from this folder: `python -m unittest -v test_qr_decoder.py`.
