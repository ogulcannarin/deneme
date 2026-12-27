# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_expense_store.py`, the acceptance suite the task owner approved before any code was written (ts6b10b767b0fa).
- Run: docker sandbox, `python -m unittest -v test_expense_store.py`.
- Result: 58 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python harcama.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ay_siniri_yil_gecisi | passed |
| test_ay_toplami_yalnizca_o_ayi_toplar | passed |
| test_ayni_aydaki_iki_harcama_toplanir | passed |
| test_binlik_nokta_tam_sayi_kabul_edilir | passed |
| test_binlik_nokta_tutar_metni_saklanir | passed |
| test_binlik_ve_tamsayi_tutarlar_ay_toplamina_girer | passed |
| test_bir_kurus_kabul_edilir | passed |
| test_cok_kelimeli_aciklama_degismeden_saklanir | passed |
| test_cok_kelimeli_aciklama_listelenir | passed |
| test_diger_ayin_toplami | passed |
| test_ekle_kaydedildi_yazar | passed |
| test_en_buyuk_ay_zorunlu | passed |
| test_en_buyuk_az_harcama_hepsini_doner | passed |
| test_en_buyuk_en_buyukleri_gosterir | passed |
| test_en_buyuk_gecersiz_ay_cikis_kodu_2 | passed |
| test_en_buyuk_istenen_sayi_kadar_doner | passed |
| test_en_buyuk_istenenden_az_varsa_hepsini_gosterir | passed |
| test_en_buyuk_satir_bicimi | passed |
| test_en_buyuk_sayisal_sirala | passed |
| test_en_buyuk_tutari_metin_olarak_doner | passed |
| test_en_buyuk_yalniz_o_ay | passed |
| test_en_buyuk_yalniz_secilen_ayi_gosterir | passed |
| test_entries_ekleme_sirasini_korur | passed |
| test_gecersiz_tutar_valueerror_verir | passed |
| test_harfli_tutar_cikis_kodu_2 | passed |
| test_hatali_binlik_bicimler_reddedilir | passed |
| test_kayit_tutar_aciklama_ve_tarihi_saklar | passed |
| test_kayitlar_dosyada_kalir | passed |
| test_listele_iki_harcamayi_birlikte_gosterir | passed |
| test_listele_kaydedilen_harcamayi_gosterir | passed |
| test_noktali_tutar_cikis_kodu_2 | passed |
| test_program_binlik_tutar_listelenir | passed |
| test_program_binlik_ve_tamsayi_toplami | passed |
| test_program_tamsayi_tutar_listelenir | passed |
| test_program_yeni_tutar_kalici | passed |
| test_taksit_ay_sonu_gunu | passed |
| test_taksit_ay_toplamina_girer | passed |
| test_taksit_aylara_bolunur | passed |
| test_taksit_bu_ay_listelenir_ve_kalir | passed |
| test_taksit_cok_kelimeli_aciklama | passed |
| test_taksit_dosyada_kalir | passed |
| test_taksit_gecersiz_sayi_valueerror | passed |
| test_taksit_gecersiz_tutar_valueerror | passed |
| test_taksit_harfli_sayi_cikis_kodu_2 | passed |
| test_taksit_sayisi_sifir_cikis_kodu_2 | passed |
| test_taksit_tek_taksit | passed |
| test_taksit_toplam_yalniz_bu_ay_taksidi | passed |
| test_taksit_toplami_tutara_esit | passed |
| test_taksit_yil_gecisi | passed |
| test_tamsayi_tutar_metni_saklanir | passed |
| test_tek_ondalik_basamak_kabul_edilir | passed |
| test_toplam_ay_ve_bugun_ayri | passed |
| test_toplam_gecmis_ay_yil_sinirini_toplar | passed |
| test_toplam_gelecek_ay_sifir_gosterir | passed |
| test_toplam_harcamasiz_ay_sifir_gosterir | passed |
| test_toplam_iki_harcamanin_toplamini_gosterir | passed |
| test_toplam_kapatilip_acildiktan_sonra_korunur | passed |
| test_toplam_verilen_ay_o_ayi_gosterir | passed |

Run them locally from this folder: `python -m unittest -v test_expense_store.py`.
