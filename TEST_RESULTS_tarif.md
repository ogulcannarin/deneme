# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tarif.py`, the acceptance suite the task owner approved before any code was written (ts1342bbd45862).
- Run: docker sandbox, `python -m unittest -v test_tarif.py`.
- Result: 40 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python tarif.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_birlestir_bos_birim | passed |
| test_birlestir_buyuk_kucuk_harf | passed |
| test_birlestir_farkli_birim_ayri | passed |
| test_birlestir_siralama | passed |
| test_birlestir_toplar | passed |
| test_miktar_oku_bicim_hatasi | passed |
| test_miktar_oku_eksi_hatasi | passed |
| test_miktar_oku_en_kucuk_pozitif | passed |
| test_miktar_oku_karma | passed |
| test_miktar_oku_kesir | passed |
| test_miktar_oku_ondalik | passed |
| test_miktar_oku_sifir_hatasi | passed |
| test_miktar_oku_sifir_payda | passed |
| test_miktar_oku_tam_sayi | passed |
| test_miktar_yaz_gidis_donus | passed |
| test_miktar_yaz_karma | passed |
| test_miktar_yaz_kesir | passed |
| test_miktar_yaz_sade | passed |
| test_miktar_yaz_tam | passed |
| test_olcekle_bir_kisi | passed |
| test_olcekle_degistirmez | passed |
| test_olcekle_kisi_hatasi | passed |
| test_olcekle_oranli | passed |
| test_olcekle_sonra_birlestir | passed |
| test_program_bozuk_tarif | passed |
| test_program_dosya_yok | passed |
| test_program_gecersiz_kisi_goster | passed |
| test_program_gecersiz_kisi_liste | passed |
| test_program_goster | passed |
| test_program_goster_kisi | passed |
| test_program_liste | passed |
| test_program_liste_kisi | passed |
| test_tarif_oku_baslik_hatasi | passed |
| test_tarif_oku_bos_birim | passed |
| test_tarif_oku_bosluk_ve_bos_satir | passed |
| test_tarif_oku_eksik_alan | passed |
| test_tarif_oku_gecersiz_miktar | passed |
| test_tarif_oku_kisi_sinir | passed |
| test_tarif_oku_satir_numarasi | passed |
| test_tarif_oku_yapi | passed |

Run them locally from this folder: `python -m unittest -v test_tarif.py`.
