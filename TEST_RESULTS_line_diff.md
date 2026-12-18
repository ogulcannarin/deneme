# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_line_diff.py`, the acceptance suite the task owner approved before any code was written (ts04c90881f3a1).
- Run: docker sandbox, `python -m unittest -v test_line_diff.py`.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_apply_a_fazla_islem_hata | passed |
| test_apply_a_tuketilmezse_hata | passed |
| test_apply_bilinmeyen_islem_hata | passed |
| test_apply_bos_a_ekleme | passed |
| test_apply_diff_ile_b_yi_verir | passed |
| test_apply_esit_satir_eslesmezse_hata | passed |
| test_apply_ornek_uygular | passed |
| test_apply_silme_eslesmezse_hata | passed |
| test_apply_yeni_liste_dondurur_ve_a_degismez | passed |
| test_ayni_listeler_yalniz_esittir | passed |
| test_bos_girdiler | passed |
| test_degisiklik_blogunda_once_silme_sonra_ekleme | passed |
| test_ekleme_sonrasi_silme_gelmez | passed |
| test_esit_sayisi_lcs_uzunluguna_esit | passed |
| test_eski_metin_geri_kazanilir | passed |
| test_islem_kodlari_yalniz_uclu | passed |
| test_ornek_diff_tam_olarak_beklenen | passed |
| test_stats_bos | passed |
| test_stats_ornek | passed |
| test_stats_sayimlari_toplam | passed |
| test_tekrarli_satirlar_lcs | passed |
| test_yeni_metin_geri_kazanilir | passed |
| test_yuz_satirdan_buyuk_girdi_dogru_fark | passed |

Run them locally from this folder: `python -m unittest -v test_line_diff.py`.
