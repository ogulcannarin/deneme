# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bitki_db.py`, the acceptance suite the task owner approved before any code was written (ts87bffcd7a852).
- Run: docker sandbox, `python -m unittest -v test_bitki_db.py`.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python bitki.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_aralik_disi_hata | passed |
| test_aralik_siniri_kabul | passed |
| test_aralik_tam_sayi_degil_hata | passed |
| test_artik_yil_tarihi | passed |
| test_ayni_ad_cikis_2_kayit_degismez | passed |
| test_ayni_ad_hata_buyuk_kucuk | passed |
| test_bos_ad_hata | passed |
| test_bos_veritabani_durum_bos | passed |
| test_buyuk_kucuk_harf_arama | passed |
| test_cok_kelimeli_ad_sulama | passed |
| test_durum_bitki_yok | passed |
| test_durum_bugun_satiri | passed |
| test_durum_gecikti_ve_sonra | passed |
| test_durum_sirali | passed |
| test_ekle_eklendi_yazar | passed |
| test_ekle_sonraki_tarih | passed |
| test_eksik_komut_cikis_2 | passed |
| test_gecersiz_aralik_cikis_2 | passed |
| test_gecersiz_tarih_cikis_2 | passed |
| test_gecersiz_tarih_ekle_hata | passed |
| test_gecmis_eskiden_yeniye | passed |
| test_gecmis_her_tarih_satirda | passed |
| test_gecmis_olmayan_keyerror | passed |
| test_geriye_sulama_reddedilir | passed |
| test_olmayan_bitki_mesaji | passed |
| test_olusturma_tablo | passed |
| test_sil_buyuk_kucuk_harf | passed |
| test_sil_diger_bitkileri_korur | passed |
| test_sil_gecmisi_de_siler | passed |
| test_sil_olmayan_keyerror | passed |
| test_sil_siler_ve_durum_bos | passed |
| test_sula_ayni_gun_kabul | passed |
| test_sula_eklenme_oncesi_hata | passed |
| test_sula_gecersiz_tarih_hata | passed |
| test_sula_olmayan_bitki_gecersiz_tarih | passed |
| test_sula_olmayan_bitki_keyerror | passed |
| test_sula_onceki_tarih_hata | passed |
| test_sula_sonraki_tarih | passed |
| test_sula_sonraki_tarihi_yazar | passed |
| test_veri_sqlite_dosyasinda | passed |
| test_veri_yeniden_baslatmada_kalir | passed |

Run them locally from this folder: `python -m unittest -v test_bitki_db.py`.
