# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_spend_record.py`, the acceptance suite the task owner approved before any code was written (ts92f9e806c48e).
- Run: docker sandbox, `python -m unittest -v test_spend_record.py`.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_ayni_id | passed |
| test_alanlar_ve_esitlik | passed |
| test_all_gune_gore | passed |
| test_ay_siniri | passed |
| test_by_category_bicim | passed |
| test_by_category_toplamlar | passed |
| test_by_category_yok_kategori | passed |
| test_cents_siniri | passed |
| test_from_csv_alan_sayisi | passed |
| test_from_csv_baslik | passed |
| test_from_csv_gecersiz_kayit | passed |
| test_from_csv_geri_okuma | passed |
| test_from_csv_tam_sayi | passed |
| test_from_csv_tekrar_id | passed |
| test_gun_bicimi_hatali | passed |
| test_gun_siniri | passed |
| test_id_en_az_bir | passed |
| test_kategori | passed |
| test_largest_esitlik_id | passed |
| test_largest_sifir_ve_fazla | passed |
| test_largest_siralama | passed |
| test_month_total_bicim | passed |
| test_month_total_bos_ay | passed |
| test_month_total_toplam | passed |
| test_record_gecersiz_girdi | passed |
| test_record_ilk_kayit | passed |
| test_record_sonraki_id | passed |
| test_remove_kaldirir | passed |
| test_remove_yok_id | passed |
| test_repo_ozniteligi | passed |
| test_takvim_denetimi_yok | passed |
| test_to_csv_bicimi | passed |
| test_to_csv_bos_depo | passed |

Run them locally from this folder: `python -m unittest -v test_spend_record.py`.
