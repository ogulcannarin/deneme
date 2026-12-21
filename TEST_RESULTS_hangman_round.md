# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hangman_round.py`, the acceptance suite the task owner approved before any code was written (tsfda148035f61).
- Run: docker sandbox, `python -m unittest -v test_hangman_round.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_yanlis_harf_her_seferinde_can_goturur | passed |
| test_bir_can_kalinca_hala_playing | passed |
| test_can_sifira_inince_lost | passed |
| test_dogru_harf_can_goturmez | passed |
| test_dogru_harf_true_dondurur | passed |
| test_kazanma_kalan_canla_won | passed |
| test_lives_parantezsiz_okunur | passed |
| test_masked_tahmin_edilen_harfleri_gosterir | passed |
| test_masked_yanlis_harfi_gostermez | passed |
| test_son_harf_olmadan_won_degil | passed |
| test_state_parantezsiz_okunur | passed |
| test_tek_canla_tek_yanlis_tahmin_lost | passed |
| test_tum_harfler_tahmin_edilince_won | passed |
| test_yanlis_harf_bir_can_goturur | passed |
| test_yanlis_harf_false_dondurur | passed |
| test_yeni_oyun_playing_ve_gizli_kelime | passed |

Run them locally from this folder: `python -m unittest -v test_hangman_round.py`.
