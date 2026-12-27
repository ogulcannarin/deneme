# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_seating_planner.py`, the acceptance suite the task owner approved before any code was written (tsd3397a205ce2).
- Run: docker sandbox, `python -m unittest -v test_seating_planner.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_aile_ayni_masada | passed |
| test_aile_ici_ayri_istek_bolunur | passed |
| test_aile_masaya_sigmiyor_hata | passed |
| test_aile_ve_ayri_birlikte | passed |
| test_ayri_tutulanlar_farkli_masa | passed |
| test_ayri_tutulanlar_ucuncu_masa | passed |
| test_gelmeyen_yerlesmez | passed |
| test_gelmeyenin_koltugu_bosalir | passed |
| test_her_misafir_tek_masada | passed |
| test_masa_kapasitesi_asilmaz | passed |
| test_masa_listesi_satirlari | passed |
| test_masa_listesi_sirali | passed |
| test_seat_sonucu_listeye_gider | passed |
| test_tam_kapasite_kabul | passed |
| test_toplam_koltuk_yetersiz_hata | passed |

Run them locally from this folder: `python -m unittest -v test_seating_planner.py`.
