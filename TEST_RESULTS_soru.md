# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_soru.py`, the acceptance suite the task owner approved before any code was written (ts3471aca89b83).
- Run: docker sandbox, `python -m unittest -v test_soru.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python soru.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_db_ekle_bos_cevap_hata | passed |
| test_db_ekle_bos_konu_hata | passed |
| test_db_ekle_bos_soru_hata | passed |
| test_db_ekle_bosluklar_atilir | passed |
| test_db_ekle_hata_kayit_yok | passed |
| test_db_ekle_ilk_numara_bir | passed |
| test_db_ekle_sadece_bosluk_hata | passed |
| test_db_ekle_sirali_numara | passed |
| test_db_istatistik_bos_liste | passed |
| test_db_istatistik_konu_sirasi | passed |
| test_db_istatistik_sayilar | passed |
| test_db_istatistik_tum_yanitlar | passed |
| test_db_siradaki_bos_none | passed |
| test_db_siradaki_en_az_dogru | passed |
| test_db_siradaki_esitlik | passed |
| test_db_siradaki_konu_filtresi | passed |
| test_db_siradaki_konu_tam_ad | passed |
| test_db_siradaki_konu_yok_none | passed |
| test_db_tablolar_olusur | passed |
| test_db_yanitla_buyuk_kucuk_bosluk | passed |
| test_db_yanitla_dogru_true | passed |
| test_db_yanitla_her_cevap_kaydedilir | passed |
| test_db_yanitla_olmayan_keyerror | passed |
| test_db_yanitla_yanlis_false | passed |
| test_program_bilinmeyen_komut | passed |
| test_program_bos_metin_hata | passed |
| test_program_cok_kelimeli_konu | passed |
| test_program_ekle_eklendi_numara | passed |
| test_program_eksik_arguman | passed |
| test_program_hic_komut | passed |
| test_program_istatistik | passed |
| test_program_istatistik_bos | passed |
| test_program_istatistik_kalici | passed |
| test_program_numara_ve_kalicilik | passed |
| test_program_olmayan_no | passed |
| test_program_sayi_olmayan_no | passed |
| test_program_sor_bos | passed |
| test_program_sor_en_az_dogru | passed |
| test_program_sor_konu_bos | passed |
| test_program_veritabani_dosyasi | passed |
| test_program_yanitla_dogru | passed |
| test_program_yanitla_yanlis | passed |

Run them locally from this folder: `python -m unittest -v test_soru.py`.
