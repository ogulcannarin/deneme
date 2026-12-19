# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tennis_match.py`, the acceptance suite the task owner approved before any code was written (tsa296e1b3d254).
- Run: docker sandbox, `python -m unittest -v test_tennis_match.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_40_40_avantaj_gosterimi | passed |
| test_avantajli_oyuncu_kaybederse_40_40 | passed |
| test_avantajli_oyuncu_kazanir | passed |
| test_ayni_isimler_valueerror | passed |
| test_best_of_3_ve_5_kabul | passed |
| test_best_of_5_uc_set_gerekir | passed |
| test_best_of_gecersiz_degerler_valueerror | passed |
| test_best_of_varsayilan_3 | passed |
| test_bilinmeyen_oyuncu_valueerror | passed |
| test_bitmis_mac_bilinmeyen_isim_valueerror | passed |
| test_ilk_servis_A_ve_oyun_sonunda_degisir | passed |
| test_mac_bitince_game_score_0_0 | passed |
| test_mac_bitince_point_MatchOver | passed |
| test_mac_bitince_server_MatchOver | passed |
| test_mac_iki_set_ile_biter | passed |
| test_matchover_exception_turu | passed |
| test_modul_sinif_tanimlari | passed |
| test_oyun_4_sayi_ile_kazanilir | passed |
| test_servis_oyun_ortasinda_degismez | passed |
| test_servis_set_degisince_surer | passed |
| test_set_6_0_yeni_set_hemen_eklenir | passed |
| test_set_6_4 | passed |
| test_set_6_5_devam_eder_7_5_biter | passed |
| test_skor_0_15_30_40 | passed |
| test_son_set_tiebreak_uygulanir | passed |
| test_sonraki_set_tiebreak_ilk_servis_olmayan | passed |
| test_tiebreak_7_6_kazanan | passed |
| test_tiebreak_ara_skor_ham_sayi | passed |
| test_tiebreak_baslar_6_6 | passed |
| test_tiebreak_iki_sayi_fark | passed |
| test_tiebreak_kaybeden_6_7 | passed |
| test_tiebreak_servis_sirasi | passed |
| test_winner_B_kazanir | passed |
| test_winner_mac_surerken_None | passed |

Run them locally from this folder: `python -m unittest -v test_tennis_match.py`.
