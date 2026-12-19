# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_floor_coverage.py`, the acceptance suite the task owner approved before any code was written (tsbb2581f51cbf).
- Run: docker sandbox, `python -m unittest -v test_floor_coverage.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_60_parca_kabul | passed |
| test_61_parca_hatasi | passed |
| test_ayrik_parcalar_toplanir | passed |
| test_bare_disa_tasma | passed |
| test_bare_kenar_temas | passed |
| test_bare_ornek | passed |
| test_bare_parca_yok | passed |
| test_bare_tamamen_kapali | passed |
| test_bos_liste | passed |
| test_deepest_bos | passed |
| test_deepest_kenar_temas | passed |
| test_deepest_kose_temas | passed |
| test_deepest_negatif | passed |
| test_deepest_ornek | passed |
| test_deepest_tam_k_alani | passed |
| test_deepest_tek_parca | passed |
| test_deepest_uc_ust_uste | passed |
| test_gecersiz_oda_hatasi | passed |
| test_gecersiz_parca_hatasi | passed |
| test_kenar_komsu_toplanir | passed |
| test_milyar_olcek | passed |
| test_negatif_koordinat | passed |
| test_ornek_kapsama | passed |
| test_outline_bos | passed |
| test_outline_cerceve | passed |
| test_outline_kose_temas | passed |
| test_outline_negatif | passed |
| test_outline_ornek | passed |
| test_outline_ortak_kenar_haric | passed |
| test_outline_tek_parca | passed |
| test_tek_parca | passed |
| test_ustuste_bir_kez_sayilir | passed |

Run them locally from this folder: `python -m unittest -v test_floor_coverage.py`.
