# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fraction_calc.py`, the acceptance suite the task owner approved before any code was written (ts7122a9d19cc1).
- Run: docker sandbox, `python -m unittest -v test_fraction_calc.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_oncelik_soldan_saga | passed |
| test_bilinmeyen_karakter_hatasi | passed |
| test_bolme_tam_kesir_doner | passed |
| test_bos_ifade_hatasi | passed |
| test_bosluk_yok_sayilir | passed |
| test_carpma_bolme_oncelik | passed |
| test_carpma_ve_cikarma | passed |
| test_dengesiz_parantez_hatasi | passed |
| test_eksik_islenen_hatasi | passed |
| test_kesin_toplam_tam_kesir | passed |
| test_parantez_gruplama | passed |
| test_sifira_bolme_hatasi | passed |
| test_tam_sayi_toplami_kesir_doner | passed |
| test_tekli_eksi | passed |

Run them locally from this folder: `python -m unittest -v test_fraction_calc.py`.
