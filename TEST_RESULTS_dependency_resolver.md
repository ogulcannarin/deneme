# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_dependency_resolver.py`, the acceptance suite the task owner approved before any code was written (ts5feef0b7406a).
- Run: docker sandbox, `python -m unittest -v test_dependency_resolver.py`.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_01_kesin_surum_secilir | passed |
| test_02_bagimlilik_birlikte_secilir | passed |
| test_03_en_yeni_surum_secilir | passed |
| test_04_aralik_ust_siniri_haric | passed |
| test_05_surumler_sayisal_karsilastirilir | passed |
| test_06_ciplak_surum_tam_eslesme | passed |
| test_07_alt_sinir_dahil | passed |
| test_08_ust_sinir_dahil | passed |
| test_09_ust_sinir_haric | passed |
| test_10_alt_sinir_haric | passed |
| test_11_esitsizlik_kosulu | passed |
| test_12_dogrudan_cakisma_mesaji | passed |
| test_13_cakisan_bagimlilik_mesaji | passed |
| test_14_eksik_paket_cakismasi | passed |
| test_15_oncelik_sirasi_paket_bazli | passed |
| test_16_gecerli_en_yeni_surum_bagimlilikla | passed |
| test_17_kurulum_sirasi_zincir | passed |
| test_18_kurulum_sirasi_her_paket_bir_kez | passed |
| test_19_elmas_bagimlilik | passed |
| test_20_cozum_yokken_kurulum_sirasi | passed |
| test_21_birden_fazla_istek | passed |

Run them locally from this folder: `python -m unittest -v test_dependency_resolver.py`.
