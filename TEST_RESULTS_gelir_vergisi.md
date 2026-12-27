# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_gelir_vergisi.py`, the acceptance suite the task owner approved before any code was written (tsbc80c41a6dea).
- Run: docker sandbox, `python -m unittest -v test_gelir_vergisi.py`.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_dilim_vergileri_toplami_toplam_vergidir | passed |
| test_gelir_ikinci_dilim_sinirinda | passed |
| test_gelir_tam_dilim_siniri | passed |
| test_iki_dilim_ikinci_dilimde | passed |
| test_sifir_gelir | passed |
| test_son_dilim_ustu_son_yuzdeyle_vergilenir | passed |
| test_sonuc_anahtarlari | passed |
| test_tek_dilim_altinda_gelir | passed |
| test_tek_dilim_ust_sinir_ustu | passed |
| test_uc_dilim_toplam_ve_dilim_vergileri | passed |
| test_yalnizca_ilk_dilim_doldu | passed |
| test_yuzde_ondalikli_oran | passed |

Run them locally from this folder: `python -m unittest -v test_gelir_vergisi.py`.
