# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_lig_takim.py`, the acceptance suite the task owner approved before any code was written (ts2e8dcdce4d57).
- Run: docker sandbox, `python -m unittest -v test_lig_takim.py`.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ad_bas_son_bosluk_atilir | passed |
| test_alfabetik_kod_noktasi_sirasi | passed |
| test_atilan_siralamasi | passed |
| test_averaj_atilan_eksi_yenilen | passed |
| test_averaj_atilandan_once | passed |
| test_averaj_siralamasi | passed |
| test_ayni_eslesme_valueerror | passed |
| test_ayni_takim_valueerror | passed |
| test_baslangic_degerleri | passed |
| test_beraberlik_kaydi | passed |
| test_bicimsiz_satir_valueerror | passed |
| test_birden_fazla_mac_toplami | passed |
| test_bos_ad_valueerror | passed |
| test_cok_haneli_gol | passed |
| test_cok_kelimeli_bosluklu_tire | passed |
| test_eksik_takim_keyerror | passed |
| test_galibiyet_kaydi | passed |
| test_hatali_mac_degistirmez | passed |
| test_lider_bos_lig_none | passed |
| test_lider_ilk_takim | passed |
| test_mac_ekle_beraberlik_kaydi | passed |
| test_mac_ekle_iki_takim_kaydi | passed |
| test_maglubiyet_kaydi | passed |
| test_puan_3_1_0 | passed |
| test_puan_oynanandan_once | passed |
| test_rovans_izinli | passed |
| test_tablo_anahtarlari | passed |
| test_tablo_bos_lig | passed |
| test_tablo_metni_bicimi | passed |
| test_tablo_metni_bos_lig | passed |
| test_tablo_puan_siralamasi | passed |
| test_takim_adi_tablo_kirpilir | passed |
| test_takim_ekle_bos_valueerror | passed |
| test_takim_ekle_buyuk_kucuk_farkli | passed |
| test_takim_ekle_tekrar_valueerror | passed |
| test_temel_satir_cozumleme | passed |
| test_tire_ad_icinde | passed |
| test_tire_bosluksuz | passed |

Run them locally from this folder: `python -m unittest -v test_lig_takim.py`.
