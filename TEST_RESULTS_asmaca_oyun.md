# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_asmaca_oyun.py`, the acceptance suite the task owner approved before any code was written (ts555042e67b41).
- Run: docker sandbox, `python -m unittest -v test_asmaca_oyun.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python asmaca.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_a_z_disi_kelime_valueerror | passed |
| test_ayni_harf_buyuk_kucuk_denenmis | passed |
| test_bitmis_oyunda_tahmin_valueerror | passed |
| test_bos_kelime_valueerror | passed |
| test_buyuk_harf_kucuk_harfe_cevrilir | passed |
| test_can_ozniteligi_kalan_can | passed |
| test_can_sinir_degerleri | passed |
| test_denenmis_harf_valueerror | passed |
| test_dogru_tahmin_true_can_degismez | passed |
| test_durum_kaybetti_can_sifir | passed |
| test_durum_kazandi | passed |
| test_durum_surerken | passed |
| test_gecersiz_tahmin_valueerror_can_degismez | passed |
| test_gorunum_bicimi | passed |
| test_kurucu_gecerli_kelime_kabul | passed |
| test_program_baslangic_ve_tahmin_satiri | passed |
| test_program_bos_satirlar_atlanir | passed |
| test_program_buyuk_harf_tahmini | passed |
| test_program_buyuk_harf_tekrar_hata | passed |
| test_program_can_secenegi_sinir | passed |
| test_program_gecersiz_can_kodu_2 | passed |
| test_program_gecersiz_kelime_kodu_2 | passed |
| test_program_girdi_biterse_yarida_kaldi | passed |
| test_program_hata_satiri_durum_satiri | passed |
| test_program_kaybetme | passed |
| test_program_kazanma_kalan_girdi_okunmaz | passed |
| test_program_sayi_olmayan_can_kodu_2 | passed |
| test_program_varsayilan_can | passed |
| test_varsayilan_can_altı | passed |
| test_yanlis_tahmin_false_can_bir_azalir | passed |

Run them locally from this folder: `python -m unittest -v test_asmaca_oyun.py`.
