# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_word_tally.py`, the acceptance suite the task owner approved before any code was written (tsb90d4913d7aa).
- Run: docker sandbox, `python -m unittest -v test_word_tally.py`.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayrac_bosluk_noktalama | passed |
| test_bitisik_harf_birlesir | passed |
| test_bos_metin | passed |
| test_buyuk_kucuk_harf_birlesir | passed |
| test_coklu_sira_azalan | passed |
| test_donus_tipi | passed |
| test_esitlik_kesimde_alfabetik | passed |
| test_esitlikte_alfabetik | passed |
| test_kelimesiz_metin | passed |
| test_n_bir_kabul | passed |
| test_n_eksi_hata | passed |
| test_n_fazla_hepsi | passed |
| test_n_ile_kesilir | passed |
| test_n_sifir_hata | passed |
| test_n_tam_kelime_sayisi | passed |
| test_rakam_ayrac | passed |
| test_sayi_ve_siralama_birlikte | passed |
| test_sonuc_kucuk_harf | passed |
| test_tek_kelime_sayilir | passed |
| test_turkce_harfler | passed |

Run them locally from this folder: `python -m unittest -v test_word_tally.py`.
