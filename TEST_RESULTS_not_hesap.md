# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_not_hesap.py`, the acceptance suite the task owner approved before any code was written (tsd0d87773ddb6).
- Run: docker sandbox, `python -m unittest -v test_not_hesap.py`.
- Result: 62 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ad_bos_reddedilir | passed |
| test_agirlik_kucuk_pozitif_kabul | passed |
| test_agirlik_negatif_reddedilir | passed |
| test_agirlik_sifir_reddedilir | passed |
| test_agirlik_toplami_100_degilse_hata | passed |
| test_agirlik_yuz_kabul | passed |
| test_agirlik_yuzun_ustu_reddedilir | passed |
| test_agirlikli_hesap | passed |
| test_ayni_numara_ikinci_kez_hata | passed |
| test_bilinmeyen_ogrenci_harf_keyerror | passed |
| test_bilinmeyen_ogrenci_ortalama_keyerror | passed |
| test_bos_sinif_metni | passed |
| test_bos_sinif_siralama | passed |
| test_degerlendirme_ozellikleri | passed |
| test_eksik_puan_sifir_sayilir | passed |
| test_esik_degerleri | passed |
| test_esitlikte_numara_sayisal | passed |
| test_farkli_numara_eklenir | passed |
| test_final_40_altinda_ff | passed |
| test_final_40_altinda_ff_harf | passed |
| test_final_40_ve_ustu_normal | passed |
| test_final_40_ve_ustu_normal_harf | passed |
| test_final_adi_tam_final_olmali | passed |
| test_final_girilmemisse_ff | passed |
| test_final_verilmezse_normal | passed |
| test_final_yoksa_normal_harf | passed |
| test_gecerli_sinif_kurulur | passed |
| test_girilmemis_puanlar_dahil_edilmez | passed |
| test_hic_puan_yoksa_valueerror | passed |
| test_iki_ogrenci_metni | passed |
| test_iki_ondalik_yuvarlanir | passed |
| test_istatistik_bilinmeyen_keyerror | passed |
| test_istatistik_degerleri | passed |
| test_istatistik_iki_ondalik | passed |
| test_none_puan_sifir_sayilir | passed |
| test_not_eksi_reddedilir | passed |
| test_not_gir_bilinmeyen_degerlendirme_keyerror | passed |
| test_not_gir_bilinmeyen_ogrenci_keyerror | passed |
| test_not_none_reddedilir | passed |
| test_not_sinirlari_kabul | passed |
| test_not_yuzun_ustu_reddedilir | passed |
| test_numara_bir_hane_kabul | passed |
| test_numara_bos_reddedilir | passed |
| test_numara_harf_icerirse_reddedilir | passed |
| test_numara_on_bir_hane_reddedilir | passed |
| test_numara_on_hane_kabul | passed |
| test_ogrenci_ad_bos_reddedilir | passed |
| test_ogrenci_ozellikleri | passed |
| test_ortalama_agirlikli | passed |
| test_ortalamaya_gore_azalan | passed |
| test_puan_eksi_reddedilir | passed |
| test_puan_sinirlari_kabul | passed |
| test_puan_yuzun_ustu_reddedilir | passed |
| test_puansiz_ogrenci_siralamada | passed |
| test_sifir_puan_girilmis_sayilir | passed |
| test_sinif_agirlik_toplami_hata | passed |
| test_sinif_ayni_ad_hata | passed |
| test_sinif_ortalamasi_formati | passed |
| test_sinif_ortalamasi_ham_ortalamadan | passed |
| test_sonda_satir_sonu_yok | passed |
| test_tek_ogrenci_metni | passed |
| test_tekrar_giris_eskisinin_yerine | passed |

Run them locally from this folder: `python -m unittest -v test_not_hesap.py`.
