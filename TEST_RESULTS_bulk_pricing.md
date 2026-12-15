# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bulk_pricing.py`, the acceptance suite the task owner approved before any code was written (tsf7a96a4e3aab).
- Run: docker sandbox, `python -m unittest -v test_bulk_pricing.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adet_indirimi_yok_below_10 | passed |
| test_ayni_sku_adetleri_toplar | passed |
| test_ayni_sku_ilk_taban_fiyati_kalir | passed |
| test_birden_fazla_satir_toplami | passed |
| test_birlesik_adet_indirim_esigini_gecer | passed |
| test_bos_sku_valueerror | passed |
| test_indirimsiz_satir_toplami | passed |
| test_kurus_asagi_yuvarlanir | passed |
| test_negatif_taban_fiyat_valueerror | passed |
| test_qty_0_ve_negatif_valueerror | passed |
| test_taban_fiyat_sifir_kabul | passed |
| test_tek_satir_toplami | passed |
| test_toplam_birim_fiyati_kullanir | passed |
| test_yuzde_10_from_10_to_49 | passed |
| test_yuzde_20_from_50 | passed |

Run them locally from this folder: `python -m unittest -v test_bulk_pricing.py`.
