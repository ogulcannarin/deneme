# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_outgo_record.py`, the acceptance suite the task owner approved before any code was written (tsff98f0aced12).
- Run: docker sandbox, `python -m unittest -v test_outgo_record.py`.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| YYYY-AA biçimine uymayan ay metni month_total için ValueError fırlatır. | passed |
| test_alanlar_ve_esitlik | passed |
| test_all_gun_sonra_id_sirali | passed |
| test_ayni_id_eklenemez | passed |
| test_bos_depo_csv_yalniz_baslik | passed |
| test_by_category_toplamlar | passed |
| test_cents_sinir_degerleri | passed |
| test_csv_gidis_donus | passed |
| test_from_csv_alan_sayisi | passed |
| test_from_csv_gecersiz_kayit | passed |
| test_from_csv_sayi_alani | passed |
| test_from_csv_tekrar_eden_id | passed |
| test_from_csv_yanlis_baslik | passed |
| test_gecerli_gun_sinirlari | passed |
| test_gecersiz_gun_reddedilir | passed |
| test_id_sinir_degerleri | passed |
| test_kategori_kabul_ve_red | passed |
| test_largest_negatif_hata | passed |
| test_largest_sifir_bos_liste | passed |
| test_largest_siralama_ve_esitlik | passed |
| test_month_sinir_aylar | passed |
| test_month_total_toplam | passed |
| test_month_total_yoksa_sifir | passed |
| test_record_id_en_buyuk_arti_bir | passed |
| test_record_ilk_id_bir | passed |
| test_remove_siler_ve_yoksa_keyerror | passed |
| test_repo_ozniteligi | passed |
| test_takvim_denetimi_yok | passed |
| test_to_csv_bicimi | passed |

Run them locally from this folder: `python -m unittest -v test_outgo_record.py`.
