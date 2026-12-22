# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_ifade.py`, the acceptance suite the task owner approved before any code was written (ts416363e57892).
- Run: docker sandbox, `python -m unittest -v test_ifade.py`.
- Result: 54 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python hesap.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_atama_gosterir | passed |
| test_bas_eksi_degisken | passed |
| test_bos_metin | passed |
| test_bos_satir_atlanir | passed |
| test_bozuk_kayit | passed |
| test_carpandan_sonra_eksi | passed |
| test_carpma_once_cikarma | passed |
| test_carpma_oncelikli | passed |
| test_cik_bitirir | passed |
| test_degisken_degeri | passed |
| test_dort_hane | passed |
| test_dosya_olusur | passed |
| test_eksi_parantez | passed |
| test_eksi_sifir | passed |
| test_eksik_islem_sonu | passed |
| test_eksik_parantez | passed |
| test_gecersiz_satir | passed |
| test_girdi_biter | passed |
| test_hatali_satir_degistirmez | passed |
| test_kalici_kayit | passed |
| test_liste_bos | passed |
| test_liste_sirali | passed |
| test_negatif_ondalik | passed |
| test_on_hane | passed |
| test_ondalik_basamak | passed |
| test_ondalik_dort | passed |
| test_ondalik_gecersiz_metin | passed |
| test_ondalik_on | passed |
| test_ondalik_on_bir | passed |
| test_ondalik_sayi | passed |
| test_ondalik_sifir | passed |
| test_parantez | passed |
| test_saklanan_yuvarlanmaz | passed |
| test_sifir_hane | passed |
| test_sifira_bolme | passed |
| test_sifira_bolme_satiri | passed |
| test_sil | passed |
| test_sil_tanimsiz | passed |
| test_silme_kalici | passed |
| test_soldan_saga_bolme | passed |
| test_soldan_saga_cikarma | passed |
| test_sondaki_sifirlar | passed |
| test_tam_sayi_bicimi_hesap | passed |
| test_tam_sayi_girdisi | passed |
| test_tam_sayi_gosterimi | passed |
| test_tanimsiz_degisken | passed |
| test_tanimsiz_satir | passed |
| test_taninmayan_karakter | passed |
| test_varsayilan_iki_hane | passed |
| test_varsayilan_iki_hane_programi | passed |
| test_yalniz_ifade | passed |
| test_yuvarlama_eksi_uzak | passed |
| test_yuvarlama_yukari | passed |
| test_yuvarlamayla_eksi_sifir | passed |

Run them locally from this folder: `python -m unittest -v test_ifade.py`.
