# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_meeting_slots.py`, the acceptance suite the task owner approved before any code was written (tsb601a3c26945).
- Run: docker sandbox, `python -m unittest -v test_meeting_slots.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| 560-570, 10 dk | passed |
| test_bir_dakikalik_gun_kabul_edilir | passed |
| test_bos_takvim_gun_basi | passed |
| test_bulunamazsa_none | passed |
| test_gun_baslangic_bitisten_buyuk_veya_esitse_valueerror | passed |
| test_gun_ici_parca_mesgul_sayilir | passed |
| test_gun_oncesi_aralik_yok_sayilir | passed |
| test_gun_sonu_asilmaz | passed |
| test_gun_sonuna_kadar_kabul | passed |
| test_iki_kisi_ortak_bos_zaman | passed |
| test_mesgul_baslangicinda_bitilebilir | passed |
| test_mesgul_bitisinde_baslanabilir | passed |
| test_mesgul_sonrasi_baslar | passed |
| test_sirasiz_ve_cakisan_araliklar | passed |
| test_sure_bir_kabul_edilir | passed |
| test_sure_sifir_veya_negatifse_valueerror | passed |
| test_tam_sigar_asilirsa_none | passed |
| test_tam_sigar_bulunur | passed |

Run them locally from this folder: `python -m unittest -v test_meeting_slots.py`.
