# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_vardiya_hesap.py`, the acceptance suite the task owner approved before any code was written (ts32309e652714).
- Run: docker sandbox, `python -m unittest -v test_vardiya_hesap.py`.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python vardiya.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ayni_baslangic_bitis_reddedilir | passed |
| test_ayni_vardiya_zaten_var | passed |
| test_ekle_kaydeder_ve_sure_yazar | passed |
| test_fazla_mesai_esigi | passed |
| test_gece_vardiyasi_baslangic_gununde | passed |
| test_gecersiz_ay_hata | passed |
| test_gecersiz_mola_kaydetmez | passed |
| test_gecersiz_saat_kaydetmez | passed |
| test_gecersiz_tarih_bicimi_reddedilir | passed |
| test_kayitlar_yeniden_baslatmada_kalir | passed |
| test_liste_ay_filtresi | passed |
| test_liste_fazla_mesai_eki | passed |
| test_liste_kayit_yok | passed |
| test_liste_tarih_sonra_baslangic_sirali | passed |
| test_mola_sinir_degeri | passed |
| test_mola_suredan_duser | passed |
| test_numara_bir_artar | passed |
| test_ozet_bos_ay_sifir | passed |
| test_ozet_fazla_mesai_kayit_bazli | passed |
| test_ozet_uc_satir_toplamlar | passed |
| test_sil_kaydi_kaldirir | passed |
| test_sil_olmayan_numara_hata | passed |
| test_sil_sayi_olmayan_hata | passed |
| test_silinen_numara_yeniden_kullanilmaz | passed |
| test_sure_ayni_saat_hata | passed |
| test_sure_gece_yarisini_gecer | passed |
| test_sure_gecersiz_saat_hata | passed |
| test_sure_gunduz_vardiyasi | passed |
| test_sure_mola_dusulur | passed |
| test_sure_mola_sure_eksigi_kabul | passed |
| test_sure_mola_sureye_esit_hata | passed |
| test_sure_mola_varsayilan_sifir | passed |
| test_sure_negatif_mola_hata | passed |
| test_takvimde_olmayan_tarih_reddedilir | passed |
| test_yaz_bicimi | passed |

Run them locally from this folder: `python -m unittest -v test_vardiya_hesap.py`.
