# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_pitch_rental_store.py`, the acceptance suite the task owner approved before any code was written (tsb2292a2c6db2).
- Run: docker sandbox, `python -m unittest -v test_pitch_rental_store.py`.
- Result: 36 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python halisaha_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ayni_saha_ayni_saat_reddedilir | passed |
| test_ayni_saha_farkli_gun_kabul | passed |
| test_ayni_saha_farkli_saat_kabul | passed |
| test_balance_bilinmeyen_id | passed |
| test_balance_fiyat_eksi_kapora | passed |
| test_balance_iptal_sonrasi_bilinmeyen | passed |
| test_balance_tam_odeme_sifir | passed |
| test_book_id_dondurur | passed |
| test_cancel_bilinmeyen_id | passed |
| test_cancel_diger_kayitlari_etkilemez | passed |
| test_cancel_listeden_cikarir | passed |
| test_cancel_slotu_bosaltir | passed |
| test_cok_kelimeli_isim | passed |
| test_depozito_sifir_kabul | passed |
| test_farkli_saha_ayni_saat_kabul | passed |
| test_iki_saha_kabul | passed |
| test_kalicilik_yeni_ornek | passed |
| test_kapora_kaydedilir | passed |
| test_pitch_sifir_ve_uc_reddedilir | passed |
| test_program_cift_rezervasyon_reddi | passed |
| test_program_cok_kelimeli_isim_yazarak | passed |
| test_program_iki_saha_ayni_saat | passed |
| test_program_iptal | passed |
| test_program_kalan_borc | passed |
| test_program_kalici_iki_saha_ve_kapora | passed |
| test_program_komut_satiri | passed |
| test_program_rezervasyon_listede | passed |
| test_program_yazili_satir_girisi | passed |
| test_program_yeniden_baslatma | passed |
| test_red_sonrasi_degisiklik_yok | passed |
| test_saat_disi_reddedilir | passed |
| test_saat_sinirlari_kabul | passed |
| test_schedule_alanlari | passed |
| test_schedule_bos_liste | passed |
| test_schedule_sadece_o_gun | passed |
| test_schedule_sirali_ve_alanlar | passed |

Run them locally from this folder: `python -m unittest -v test_pitch_rental_store.py`.
