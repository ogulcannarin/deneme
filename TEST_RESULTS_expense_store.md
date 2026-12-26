# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_expense_store.py`, the acceptance suite the task owner approved before any code was written (ts7edb37fd88a0).
- Run: docker sandbox, `python -m unittest -v test_expense_store.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python harcama.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ay_siniri_yil_gecisi | passed |
| test_ay_toplami_yalnizca_o_ayi_toplar | passed |
| test_ayni_aydaki_iki_harcama_toplanir | passed |
| test_bir_kurus_kabul_edilir | passed |
| test_cok_kelimeli_aciklama_degismeden_saklanir | passed |
| test_cok_kelimeli_aciklama_listelenir | passed |
| test_diger_ayin_toplami | passed |
| test_entries_ekleme_sirasini_korur | passed |
| test_gecersiz_tutar_valueerror_verir | passed |
| test_harfli_tutar_cikis_kodu_2 | passed |
| test_kayit_tutar_aciklama_ve_tarihi_saklar | passed |
| test_kayitlar_dosyada_kalir | passed |
| test_listele_iki_harcamayi_birlikte_gosterir | passed |
| test_listele_kaydedilen_harcamayi_gosterir | passed |
| test_noktali_tutar_cikis_kodu_2 | passed |
| test_tek_ondalik_basamak_kabul_edilir | passed |
| test_toplam_iki_harcamanin_toplamini_gosterir | passed |
| test_toplam_kapatilip_acildiktan_sonra_korunur | passed |

Run them locally from this folder: `python -m unittest -v test_expense_store.py`.
