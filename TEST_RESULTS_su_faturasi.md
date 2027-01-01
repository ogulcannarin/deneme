# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_su_faturasi.py`, the acceptance suite the task owner approved before any code was written (ts56d97664a028).
- Run: docker sandbox, `python -m unittest -v test_su_faturasi.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_okuma_sifir_tuketim_verir | passed |
| test_ayni_sayacta_dusen_okuma_valueerror | passed |
| test_bir_fatura_her_ay_sirayla_doner | passed |
| test_bos_girdi_bos_liste_doner | passed |
| test_bosluktan_sonra_dusen_okuma_valueerror | passed |
| test_bosluktan_sonra_kademeli_tutar | passed |
| test_degisim_ayinda_tutar_pozitif_ve_kademeli | passed |
| test_kademe_siniri_her_ay_yeniden_baslar | passed |
| test_kademeli_tutar_iki_kademeye_yayilir | passed |
| test_okuma_bosluktan_sonra_tum_donemi_kapsar | passed |
| test_okunmayan_ay_none_doner | passed |
| test_sayac_degisiminde_tuketim_iki_sayacin_toplamidir | passed |
| test_sayac_degisiminden_sonra_yeni_sayac_farki | passed |
| test_tuketim_ardisik_okumalarin_farkidir | passed |
| test_uc_kademe_hesabi | passed |
| test_ust_sinir_tam_degerinde_dahil | passed |
| test_ust_sinirin_bir_ustunde_ikinci_kademe | passed |

Run them locally from this folder: `python -m unittest -v test_su_faturasi.py`.
