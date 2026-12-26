# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.py`, the acceptance suite the task owner approved before any code was written (tsb193674d3661).
- Run: docker sandbox, `python -m unittest -v test_feature.py`.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ayni_urun_adetleri_toplanir | passed |
| test_bilesik_indirim_toplami | passed |
| test_bilesik_indirim_yuzdesi | passed |
| test_bos_sepet_toplami_sifirdir | passed |
| test_clear_discount_tum_indirimleri_siler | passed |
| test_eksi_adet_valueerror | passed |
| test_eksi_fiyat_valueerror | passed |
| test_gecersiz_indirim_mevcutu_degistirmez | passed |
| test_grand_total_esik_ustunde_urun_toplami | passed |
| test_grand_total_iki_basamaga_yuvarlanir | passed |
| test_grand_total_urun_arti_kargo | passed |
| test_indirim_siniri_0_ve_100_kabul | passed |
| test_indirim_siniri_disi_valueerror | passed |
| test_indirim_yok_yuzde_none | passed |
| test_kargo_esik_altinda_ucret_alinir | passed |
| test_kargo_esik_esitinde_ucret_alinir | passed |
| test_kargo_esik_indirimden_sonra_olculur | passed |
| test_kargo_esik_ustunde_bedava | passed |
| test_kargo_esiksiz_her_zaman_ucret | passed |
| test_kargo_sepeti_degistirmez | passed |
| test_kargo_varsayilan_sifir | passed |
| test_merge_bosluklu_ad_ortak_sayilir | passed |
| test_merge_diger_sepet_degismez | passed |
| test_merge_fiyat_farki_valueerror_degismez | passed |
| test_merge_indirim_tasinmaz | passed |
| test_merge_kendisiyle_adetleri_ikiler | passed |
| test_merge_ortak_urun_adetleri_toplar | passed |
| test_merge_satirlari_ekler | passed |
| test_merge_yeni_urunler_sona_eklenir | passed |
| test_olmayan_urun_cikarma_keyerror | passed |
| test_set_quantity_ad_bosluklari_atilir | passed |
| test_set_quantity_adedi_gunceller | passed |
| test_set_quantity_gecersiz_adet_once_kontrol | passed |
| test_set_quantity_negatif_valueerror | passed |
| test_set_quantity_olmayan_urun_keyerror | passed |
| test_set_quantity_sifir_satiri_siler | passed |
| test_set_quantity_sinir_bir_kabul | passed |
| test_set_quantity_sira_ve_fiyati_korur | passed |
| test_set_quantity_tam_sayi_olmayan_valueerror | passed |
| test_sifir_adet_valueerror | passed |
| test_sifir_fiyat_kabul_edilir | passed |
| test_str_fiyat_kabul_edilir | passed |
| test_summary_amount_yuvarlanmaz | passed |
| test_summary_anahtarlar | passed |
| test_summary_bos_sepet | passed |
| test_summary_para_degerleri_decimal | passed |
| test_summary_satirlar_sirali_ve_alanli | passed |
| test_summary_subtotal_yuvarlar | passed |
| test_summary_total_ve_discount | passed |
| test_toplam_iki_basamaga_yuvarlanir | passed |
| test_total_kargodan_etkilenmez | passed |
| test_uc_indirim_birlesir | passed |
| test_urun_cikarma_satiri_siler | passed |
| test_urun_ekleme_toplami_hesaplar | passed |
| test_yeni_indirim_eskisinin_yerine_gecer | passed |
| test_yuzde_indirim_uygulanir | passed |

Run them locally from this folder: `python -m unittest -v test_feature.py`.
