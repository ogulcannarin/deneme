# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_gunluk_oku.py`, the acceptance suite the task owner approved before any code was written (ts803a0c4f7de3).
- Run: docker sandbox, `python -m unittest -v test_gunluk_oku.py`.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python gunluk.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_artik_yil_tarihi_gecerli | passed |
| test_bilinmeyen_seviye_bozuk | passed |
| test_bos_metin | passed |
| test_bos_satir_numara_tutar | passed |
| test_dort_satir_sayilar | passed |
| test_dosya_yok | passed |
| test_fazla_bosluk_bozuk | passed |
| test_gecerli_satir_alanlari | passed |
| test_gecersiz_gun_bicimi | passed |
| test_gecersiz_gun_metni | passed |
| test_gecersiz_takvim_gunu_kabul | passed |
| test_gercek_olmayan_tarih_bozuk | passed |
| test_gun_bos_gun_sayilar | passed |
| test_gun_filtresi_sayilar | passed |
| test_gun_ve_hatalar | passed |
| test_hatalar_listesi | passed |
| test_kucuk_harf_seviye_bozuk | passed |
| test_mesaj_bosluk_icerir | passed |
| test_saat_siniri_kabul | passed |
| test_saat_siniri_red | passed |
| test_say_bos_liste | passed |
| test_say_sayar | passed |
| test_say_yok_seviye_sifir | passed |
| test_tarih_bicimi_bozuk | passed |
| test_uc_seviye_kabul | passed |
| test_yalniz_bosluk_bozuk | passed |

Run them locally from this folder: `python -m unittest -v test_gunluk_oku.py`.
