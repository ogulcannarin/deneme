# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.py`, the acceptance suite the task owner approved before any code was written (tscaf3d56022f6).
- Run: docker sandbox, `python -m unittest -v test_feature.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_urun_adetleri_toplanir | passed |
| test_bos_sepet_toplami_sifirdir | passed |
| test_eksi_adet_valueerror | passed |
| test_eksi_fiyat_valueerror | passed |
| test_indirim_siniri_0_ve_100_kabul | passed |
| test_indirim_siniri_disi_valueerror | passed |
| test_olmayan_urun_cikarma_keyerror | passed |
| test_sifir_adet_valueerror | passed |
| test_sifir_fiyat_kabul_edilir | passed |
| test_str_fiyat_kabul_edilir | passed |
| test_toplam_iki_basamaga_yuvarlanir | passed |
| test_urun_cikarma_satiri_siler | passed |
| test_urun_ekleme_toplami_hesaplar | passed |
| test_yeni_indirim_eskisinin_yerine_gecer | passed |
| test_yuzde_indirim_uygulanir | passed |

Run them locally from this folder: `python -m unittest -v test_feature.py`.
