# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kasa_fis.py`, the acceptance suite the task owner approved before any code was written (ts77c52960bda3).
- Run: docker sandbox, `python -m unittest -v test_kasa_fis.py`.
- Result: 58 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python kasa.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_adet_negatif_hata | passed |
| test_adet_sifir_hata | passed |
| test_ayni_urun_adet_artar | passed |
| test_ayni_urun_adet_toplanir | passed |
| test_bilinmeyen_komut | passed |
| test_bos_ad_hata | passed |
| test_bos_fis | passed |
| test_bos_satir_atlanir | passed |
| test_cik_kapatir | passed |
| test_cikar_buyuk_kucuk_harf | passed |
| test_cikar_buyuk_kucuk_harf_programi | passed |
| test_cikar_cok_kelime | passed |
| test_cikar_gosterir | passed |
| test_cikar_tamamen | passed |
| test_cikar_yok_hata | passed |
| test_cikar_yok_keyerror | passed |
| test_ekle_adet_sifir_hata | passed |
| test_ekle_cok_kelimeli_ad | passed |
| test_ekle_kurus_bir | passed |
| test_ekle_satir_gosterir | passed |
| test_ekle_sifir_fiyat_hata | passed |
| test_ekle_son_sayi_adet | passed |
| test_ekle_tek_sayi_fiyat | passed |
| test_ekle_virgul_ve_lira | passed |
| test_ekleme_sirasi | passed |
| test_farkli_fiyat_fis_degismez | passed |
| test_farkli_fiyat_hata | passed |
| test_farkli_fiyat_hata_programi | passed |
| test_fis_indirimsiz | passed |
| test_fis_listesi_indirimli | passed |
| test_fiyat_bir_kurus_kabul | passed |
| test_fiyat_hatali_hata | passed |
| test_fiyat_negatif_hata | passed |
| test_fiyat_ondalik_hata | passed |
| test_fiyat_sifir_hata | passed |
| test_girdi_biter | passed |
| test_hata_sonrasi_devam | passed |
| test_ilk_yazim_korunur | passed |
| test_indirim_101_hata | passed |
| test_indirim_101_hata_programi | passed |
| test_indirim_gosterir | passed |
| test_indirim_negatif_hata | passed |
| test_indirim_sinirlar | passed |
| test_indirim_tam_sayi_degil_hata | passed |
| test_indirim_ustune_binmez | passed |
| test_ode_bicimleri | passed |
| test_ode_bos_fis | passed |
| test_ode_bos_fis_sifir | passed |
| test_ode_negatif_hata | passed |
| test_ode_para_ustu_yeni_fis | passed |
| test_ode_sifir_hata | passed |
| test_ode_tam_tutar | passed |
| test_ode_yetersiz | passed |
| test_toplam_asagi_yuvarlama | passed |
| test_toplam_indirimsiz | passed |
| test_toplam_karma_indirim | passed |
| test_yeni_fis_indirimsiz | passed |
| test_yeni_urun_satir_acar | passed |

Run them locally from this folder: `python -m unittest -v test_kasa_fis.py`.
