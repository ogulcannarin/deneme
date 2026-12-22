# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_randevu.py`, the acceptance suite the task owner approved before any code was written (ts60a35dafafbc).
- Run: docker sandbox, `python -m unittest -v test_randevu.py`.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python randevu.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_baslik_bos | passed |
| test_bilinmeyen_komut | passed |
| test_bos_araliklar_ortada | passed |
| test_bos_baslik | passed |
| test_bos_dolu_gun | passed |
| test_bos_gecersiz_tarih | passed |
| test_bos_gecersiz_tarih | passed |
| test_bos_mesai_disi_baslangic | passed |
| test_bos_mesai_disi_tasan | passed |
| test_bos_ozel_aralik | passed |
| test_bos_satirlar | passed |
| test_bos_tam_dolu | passed |
| test_bos_tum_gun | passed |
| test_bos_uc_uca_randevu | passed |
| test_bul_olmayan_keyerror | passed |
| test_bul_sozlugu | passed |
| test_cakisma_hatasi_tip | passed |
| test_cakisma_kayit_yok | passed |
| test_cakisma_kesisme_turleri | passed |
| test_cakisma_mesaji | passed |
| test_cakisma_randevu_ozelligi | passed |
| test_cok_kelimeli_baslik | passed |
| test_ekle_satir | passed |
| test_eksik_arguman | passed |
| test_ertele_cakisma | passed |
| test_ertele_cakisma_yerinde | passed |
| test_ertele_gecersiz_saat | passed |
| test_ertele_kendisiyle_cakismaz | passed |
| test_ertele_olmayan_keyerror | passed |
| test_ertele_satir | passed |
| test_ertele_yeni_zaman | passed |
| test_farkli_gun_cakismaz | passed |
| test_gece_yarisi_gecemez | passed |
| test_gecersiz_saat | passed |
| test_gecersiz_sure | passed |
| test_gecersiz_tarih | passed |
| test_gun_bos_liste | passed |
| test_gun_bos_program | passed |
| test_gun_gecersiz_tarih | passed |
| test_gun_sirali | passed |
| test_kalici_veri | passed |
| test_kapat_veriyi_korur | passed |
| test_olmayan_numara | passed |
| test_saat_gecersiz | passed |
| test_saat_sinir_kabul | passed |
| test_sil | passed |
| test_sil_olmayan_keyerror | passed |
| test_sil_satir | passed |
| test_silinen_numara_yeniden_kullanilmaz | passed |
| test_sure_sinir | passed |
| test_sure_sinirlari_program | passed |
| test_tablo_olusur | passed |
| test_tarih_gecersiz | passed |
| test_tarih_gercek_gun | passed |
| test_uc_uca_cakismaz | passed |
| test_uc_uca_program | passed |

Run them locally from this folder: `python -m unittest -v test_randevu.py`.
