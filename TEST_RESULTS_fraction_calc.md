# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fraction_calc.py`, the acceptance suite the task owner approved before any code was written (ts6340cf5451a2).
- Run: docker sandbox, `python -m unittest -v test_fraction_calc.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_oncelik_soldan_saga_bolme | passed |
| test_ayni_oncelik_soldan_saga_cikarma | passed |
| test_bilinmeyen_karakter | passed |
| test_bolme_cikarmadan_once_gelir | passed |
| test_bos_ifade | passed |
| test_bosluklar_yok_sayilir | passed |
| test_carpma_bolme_once_gelir | passed |
| test_dengesiz_parantez | passed |
| test_eksik_islenen | passed |
| test_parantezler | passed |
| test_sifira_bolme | passed |
| test_sonuc_kesir_tipinde | passed |
| test_tam_kesir_aritmetigi | passed |
| test_tam_sayi_ve_islemler | passed |
| test_tekli_eksi | passed |

Run them locally from this folder: `python -m unittest -v test_fraction_calc.py`.
