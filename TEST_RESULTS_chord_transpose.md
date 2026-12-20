# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_chord_transpose.py`, the acceptance suite the task owner approved before any code was written (tsf3a3a863a0e0).
- Run: docker sandbox, `python -m unittest -v test_chord_transpose.py`.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_12den_buyuk_kaydirma | passed |
| test_bas_kaydirilir | passed |
| test_bemol_tablosu_sifir | passed |
| test_bemol_tablosu_tum_perdeler | passed |
| test_buyuk_akor_yukari | passed |
| test_capo_artan_sirada_0_11 | passed |
| test_capo_bas_dahil | passed |
| test_capo_bas_eslesmesi | passed |
| test_capo_bos_metin_tum_perdeler | passed |
| test_capo_gecersiz_easy_valueerror | passed |
| test_capo_gecersiz_parantez_atlanir | passed |
| test_capo_ornek_d_c_g | passed |
| test_capo_ses_esitligi | passed |
| test_capo_tum_akorlar_eslesmeli | passed |
| test_capo_tur_eslesmeli | passed |
| test_chords_used_bos | passed |
| test_chords_used_gecersizler_atlanir | passed |
| test_chords_used_parantezsiz_atlanir | passed |
| test_chords_used_sira_ve_tekrar | passed |
| test_chords_used_yazim_korunur | passed |
| test_diyez_tablosu_tum_perdeler | passed |
| test_gecersiz_akor_valueerror | passed |
| test_gecersiz_bas_valueerror | passed |
| test_kenar_kokler | passed |
| test_negatif_kaydirma | passed |
| test_ornek_d_slash_f_sharp | passed |
| test_sheet_akorlar_cevrilir_sozler_kalir | passed |
| test_sheet_bas_ile | passed |
| test_sheet_bemol_secenegi | passed |
| test_sheet_bos_metin | passed |
| test_sheet_bosluklu_parantez_degismez | passed |
| test_sheet_gecersiz_koseli_parantez_kalir | passed |
| test_sheet_negatif_kaydirma | passed |
| test_sheet_parantez_yok | passed |
| test_sheet_satir_sonlari_kalir | passed |
| test_sheet_sifir_kaydirma_yeniden_yazar | passed |
| test_sheet_varsayilan_diyez | passed |
| test_sifir_kaydirma_bb_a_sharp | passed |
| test_sifir_kaydirma_diyez_tablo | passed |
| test_tur_korunur | passed |
| test_tur_listesi_disi_valueerror | passed |

Run them locally from this folder: `python -m unittest -v test_chord_transpose.py`.
