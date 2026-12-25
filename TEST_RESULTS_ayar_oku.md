# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_ayar_oku.py`, the acceptance suite the task owner approved before any code was written (ts727af912050a).
- Run: docker sandbox, `python -m unittest -v test_ayar_oku.py`.
- Result: 40 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python ayar_fark.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ad_ve_deger_sozlugu | passed |
| test_ayni_deger_raporlanmaz | passed |
| test_bos_ad_hatali_satir | passed |
| test_bos_deger | passed |
| test_bos_eski_deger_degisen_sayilir | passed |
| test_bos_metin_bos_sozluk | passed |
| test_bos_satirlar_atlanir | passed |
| test_bos_sozlukler | passed |
| test_bosluk_atilir | passed |
| test_buyuk_kucuk_harf_ayri | passed |
| test_buyuk_kucuk_harf_farki | passed |
| test_deger_icinde_diyez | passed |
| test_deger_icinde_esittir | passed |
| test_degisen_listesi_sirali | passed |
| test_eklenen_silinen_degisen | passed |
| test_esittir_yoksa_hatali_satir | passed |
| test_hatali_satir_valueerror_turundendir | passed |
| test_ilk_hatali_satir_bildirilir | passed |
| test_listeler_alfabetik | passed |
| test_program_buyuk_kucuk_harf_farki | passed |
| test_program_cok_kelimeli_ad_ve_deger | passed |
| test_program_deger_icinde_esittir | passed |
| test_program_eklenen_sayisi_ozet | passed |
| test_program_eksik_ikinci_dosya | passed |
| test_program_eksik_ilk_dosya | passed |
| test_program_eski_dosyada_hatali_satir | passed |
| test_program_fark_listesi | passed |
| test_program_fark_yok | passed |
| test_program_iki_dosya_da_eksik | passed |
| test_program_iki_dosyada_hatali_satir | passed |
| test_program_ozet_ile_fark_yok | passed |
| test_program_ozet_sayilar | passed |
| test_program_yeni_dosyada_hatali_satir | passed |
| test_program_yorum_ve_bos_satirlar_atlanir | passed |
| test_satir_numarasi_atlananlari_sayar | passed |
| test_sonuc_uc_anahtar | passed |
| test_tekrarlanan_ad_bosluklar_atilarak_karsilastirilir | passed |
| test_tekrarlanan_ad_hatali_satir | passed |
| test_yalniz_bosluk_satiri_bos_sayilir | passed |
| test_yorum_satirlari_atlanir | passed |

Run them locally from this folder: `python -m unittest -v test_ayar_oku.py`.
