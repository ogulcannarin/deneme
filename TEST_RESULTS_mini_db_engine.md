# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_mini_db_engine.py`, the acceptance suite the task owner approved before any code was written (tsde5d18abaf93).
- Run: docker sandbox, `python -m unittest -v test_mini_db_engine.py`.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_satir_iki_kez_eklenince_iki_kayit | passed |
| test_delete_esik_degeri_dahil | passed |
| test_delete_eslesen_satirlari_siler | passed |
| test_delete_eslesme_yoksa_sifir | passed |
| test_delete_where_yoksa_tum_satirlar | passed |
| test_desteklenmeyen_veya_bozuk_sql_valueerror | passed |
| test_eksik_deger_sayisi_valueerror | passed |
| test_guncelleme_ve_silme_kalir | passed |
| test_indeks_guncelleme_ve_silme_sonrasi_dogru | passed |
| test_indeks_sorgu_sonucunu_degistirmez | passed |
| test_indeks_yeniden_acilinca_sorgu_dogru | passed |
| test_insert_satir_ekler_ve_1_doner | passed |
| test_insert_sutunlari_ada_gore_eslestirir | passed |
| test_kapatip_acinca_veri_kalir | passed |
| test_karsilastirma_operatorleri_sinirda | passed |
| test_select_and_kosulu | passed |
| test_select_belirli_sutunlar_istenen_sirada | passed |
| test_select_eslesme_yoksa_bos_liste | passed |
| test_select_star_tablo_sutun_sirasi | passed |
| test_select_where_eslesen_satirlar | passed |
| test_tamamlanmayan_ifade_degisiklik_birakmaz | passed |
| test_tek_tirnak_kacisi_korunur | passed |
| test_update_and_kosulu | passed |
| test_update_birden_fazla_sutun | passed |
| test_update_eslesen_satirlari_degistirir | passed |
| test_update_eslesme_yoksa_sifir | passed |
| test_update_where_yoksa_tum_satirlar | passed |
| test_urun_adi_product_title_degeri | passed |

Run them locally from this folder: `python -m unittest -v test_mini_db_engine.py`.
