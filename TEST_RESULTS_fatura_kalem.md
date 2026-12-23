# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fatura_kalem.py`, the acceptance suite the task owner approved before any code was written (ts4b4aecf2905a).
- Run: docker sandbox, `python -m unittest -v test_fatura_kalem.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ad_bos_hata | passed |
| test_ad_bosluklar_atilir | passed |
| test_adet_sifir_hata | passed |
| test_alanlar_verilen_degerleri_tutar | passed |
| test_ara_toplam_kalem_tutarlari_toplami | passed |
| test_ara_toplam_satiri | passed |
| test_bin_lira_tek_ayirici | passed |
| test_binlik_ayirici_ve_virgul | passed |
| test_birim_negatif_hata | passed |
| test_bos_kalem_listesi_hata | passed |
| test_genel_toplam_formulu | passed |
| test_indirim_aralik_disi_hata | passed |
| test_indirim_kalem_basina_asagi_yuvarlanir | passed |
| test_indirim_satiri_yalniz_tutar_pozitifse | passed |
| test_indirim_sifir_ve_yuz | passed |
| test_indirim_tek_kalem_asagi_yuvarlama | passed |
| test_indirim_toplami | passed |
| test_kalem_satiri_indirimsiz_tutar | passed |
| test_kdv_ayni_oran_toplanir_sonra_yuvarlanir | passed |
| test_kdv_gecerli_oranlar | passed |
| test_kdv_gecersiz_hata | passed |
| test_kdv_indirimli_tutar_uzerinden | passed |
| test_kdv_satirlari_kucukten_buyuge | passed |
| test_kdv_sifir_orani_satiri | passed |
| test_kdv_yalniz_faturadaki_oranlar_sifir_dahil | passed |
| test_kdv_yarim_kurus_yukari | passed |
| test_kucuk_tutar_iki_ondalik | passed |
| test_son_satir_genel_toplam_ve_satir_sonu_yok | passed |
| test_sozluk_anahtarlari | passed |
| test_tam_metin_satir_sirasi | passed |
| test_tutar_adet_carpi_birim | passed |
| test_yaz_indirim_yuz_kabul | passed |

Run them locally from this folder: `python -m unittest -v test_fatura_kalem.py`.
