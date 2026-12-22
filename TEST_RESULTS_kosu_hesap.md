# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kosu_hesap.py`, the acceptance suite the task owner approved before any code was written (ts9fefecf80642).
- Run: docker sandbox, `python -m unittest -v test_kosu_hesap.py`.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python kosu.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_bilinmeyen_komut | passed |
| test_bir_saat_siniri_3599_3600 | passed |
| test_bir_saat_ve_uzeri_h_dd_ss | passed |
| test_bir_saatten_kisa_d_ss | passed |
| test_bir_saniye_kabul | passed |
| test_bozuk_bicim_hata | passed |
| test_dakika_60_hata | passed |
| test_dakika_saniye_bicimi | passed |
| test_dakika_ve_saniye_59_kabul | passed |
| test_ekle_cikti_ornegi | passed |
| test_ekle_en_kucuk_mesafe_0_01 | passed |
| test_ekle_iki_ondalik_siniri | passed |
| test_ekle_mesafe_0_reddedilir | passed |
| test_ekle_virgullu_mesafe | passed |
| test_gecersiz_giris_kaydetmez | passed |
| test_gecersiz_giris_traceback_yok | passed |
| test_gecersiz_sure | passed |
| test_gecersiz_tarih_bicim | passed |
| test_gecersiz_tarih_yanlis_gun | passed |
| test_kayitlar_kapanip_acilinca_kalir | passed |
| test_kosu_dosyasi_olusur | passed |
| test_liste_ay_gecersiz | passed |
| test_liste_bos_kayit | passed |
| test_liste_siralama_ve_iki_ondalik | passed |
| test_ozet_anahtarlar | passed |
| test_ozet_ay_bos_ay | passed |
| test_ozet_ay_filtresi | passed |
| test_ozet_bos_kayit | passed |
| test_ozet_bos_liste | passed |
| test_ozet_gecersiz_ay | passed |
| test_ozet_tek_kosu | passed |
| test_ozet_toplam_ve_ortalama | passed |
| test_ozet_toplamlar_ve_ortalama | passed |
| test_rekor_ay_gecersiz | passed |
| test_rekor_en_hizli_ve_en_uzun | passed |
| test_rekor_esitlikte_eski_tarih | passed |
| test_saat_bicimde_dakika_60_hata | passed |
| test_saat_dakika_saniye_59_kabul | passed |
| test_saat_dakika_saniye_bicimi | passed |
| test_saniye_60_hata | passed |
| test_sure_sifir_hata | passed |
| test_tempo_kesir_asagi_atilir | passed |
| test_tempo_ornek_5_2_km | passed |
| test_tempo_tam_bolunen | passed |

Run them locally from this folder: `python -m unittest -v test_kosu_hesap.py`.
