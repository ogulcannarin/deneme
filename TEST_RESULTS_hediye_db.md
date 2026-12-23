# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hediye_db.py`, the acceptance suite the task owner approved before any code was written (ts481b466be4ab).
- Run: docker sandbox, `python -m unittest -v test_hediye_db.py`.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python hediye.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_db_ad_buyuk_kucuk_harf | passed |
| test_db_al_bilinmeyen_no | passed |
| test_db_al_butce_asimi_hata | passed |
| test_db_al_iki_kez_hata | passed |
| test_db_al_kalan_dondurur | passed |
| test_db_al_tam_butce_izinli | passed |
| test_db_bosluk_ad_kabul | passed |
| test_db_fikir_bilinmeyen_kisi | passed |
| test_db_fikir_butce_asabilir | passed |
| test_db_fikir_cok_kelime | passed |
| test_db_fikir_gecersiz_hata | passed |
| test_db_fikir_no_ortak | passed |
| test_db_kalan_bilinmeyen_kisi | passed |
| test_db_kalan_yalniz_alinanlar | passed |
| test_db_kisi_bos_ad_hata | passed |
| test_db_kisi_butce_kalan | passed |
| test_db_kisi_gecersiz_butce_hata | passed |
| test_db_kisi_tekrar_hata | passed |
| test_db_liste_bilinmeyen_kisi | passed |
| test_db_liste_bos | passed |
| test_db_liste_kayitlar | passed |
| test_db_numara_yeniden_kullanilmaz | passed |
| test_db_sil_alinmamis | passed |
| test_db_sil_alinmis_hata | passed |
| test_db_sil_bilinmeyen_no | passed |
| test_db_yol_tablo_olusturur | passed |
| test_program_al_alindi | passed |
| test_program_al_bilinmeyen_numara | passed |
| test_program_al_butce_yetersiz | passed |
| test_program_al_iki_kez | passed |
| test_program_al_kalici | passed |
| test_program_al_tam_butce | passed |
| test_program_basarili_cikis_0 | passed |
| test_program_bos_kisi_adi_hata | passed |
| test_program_bosluk_ayri_ad | passed |
| test_program_butce_asan_fikir | passed |
| test_program_buyuk_kucuk_harf | passed |
| test_program_cok_kelimeli_ad | passed |
| test_program_cok_kelimeli_ad_liste | passed |
| test_program_fikir_bilinmeyen_kisi | passed |
| test_program_fikir_cok_kelimeli_hediye | passed |
| test_program_fikir_eklenir | passed |
| test_program_fikir_gecersiz | passed |
| test_program_gecersiz_butce_hata | passed |
| test_program_hatali_komutlar | passed |
| test_program_kayit_yeniden_baslatma | passed |
| test_program_kisi_eklenir | passed |
| test_program_kisi_tekrar_hata | passed |
| test_program_liste_bicimi | passed |
| test_program_liste_bilinmeyen_kisi | passed |
| test_program_liste_bos | passed |
| test_program_numara_ortak | passed |
| test_program_sil_alinmis_hata | passed |
| test_program_sil_bilinmeyen_numara | passed |
| test_program_sil_silindi_ve_kalici | passed |
| test_program_silinen_numara_kullanilmaz | passed |

Run them locally from this folder: `python -m unittest -v test_hediye_db.py`.
