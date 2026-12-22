# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_metin.py`, the acceptance suite the task owner approved before any code was written (ts678ff63aa1f1).
- Run: docker sandbox, `python -m unittest -v test_metin.py`.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python metin.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ardisik_kesme_isaretleri_ayirici | passed |
| test_bas_ve_son_kesme_isareti_dahil_degil | passed |
| test_bos_dosya_uc_sifir | passed |
| test_bos_metin | passed |
| test_bos_metin_bos_liste | passed |
| test_buyuk_i_tek_kelime | passed |
| test_dosya_yok_cikis_iki | passed |
| test_en_cok_secenegi | passed |
| test_esitlikte_alfabetik | passed |
| test_harf_rakam_disi_ayirici | passed |
| test_haric_buyuk_kucuk_harf_onemsiz | passed |
| test_haric_verilmezse_hicbiri_dislanmaz | passed |
| test_haric_yalniz_liste_etkiler | passed |
| test_kesme_isareti_kelime_icinde | passed |
| test_kesme_isareti_kelime_sayilir | passed |
| test_kesme_isareti_programda | passed |
| test_kucuk_harfle_sayar | passed |
| test_n_bir_siniri | passed |
| test_n_fazla_ise_hepsi | passed |
| test_n_pozitif_tam_sayi_degilse_valueerror | passed |
| test_n_sayi_degilse_cikis_iki | passed |
| test_n_sifir_cikis_iki | passed |
| test_rakamlar_kelimeye_dahil | passed |
| test_sirali_adet | passed |
| test_sirali_kucuk_harf | passed |
| test_son_satir_sayilir | passed |
| test_turkce_utf8_dosya | passed |
| test_uc_satir_ve_liste | passed |
| test_varsayilan_bes_kelime | passed |
| test_yalniz_yeni_satir_bir_satir | passed |

Run them locally from this folder: `python -m unittest -v test_metin.py`.
