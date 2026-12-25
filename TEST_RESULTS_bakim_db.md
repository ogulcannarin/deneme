# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bakim_db.py`, the acceptance suite the task owner approved before any code was written (ts3fe9af4ee8be).
- Run: docker sandbox, `python -m unittest -v test_bakim_db.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python bakim.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_ad_harf_duyarli | passed |
| test_durum_bos_liste | passed |
| test_durum_esitlikte_ada_gore | passed |
| test_durum_gecikme_negatif | passed |
| test_durum_kalan_sifir | passed |
| test_durum_kalana_gore_sirala | passed |
| test_durum_negatif_km_hata | passed |
| test_durum_ondalik_km_hata | passed |
| test_durum_son_sonraki_coklu | passed |
| test_ekle_aralik_bir_kabul | passed |
| test_ekle_aralik_negatif_hata | passed |
| test_ekle_aralik_ondalik_hata | passed |
| test_ekle_aralik_sifir_hata | passed |
| test_ekle_ayni_ad_hata | passed |
| test_ekle_bos_ad_hata | passed |
| test_ekle_durum_yapilmamis | passed |
| test_gecmis_bilinmeyen_keyerror | passed |
| test_gecmis_eskiden_yeniye | passed |
| test_gecmis_kayit_yok | passed |
| test_program_bakim_yok | passed |
| test_program_bilinmeyen_bakim | passed |
| test_program_cok_kelimeli_ad | passed |
| test_program_durum_gecikme | passed |
| test_program_durum_kalan | passed |
| test_program_durum_simdi | passed |
| test_program_ekle_eklendi | passed |
| test_program_eski_km_hata | passed |
| test_program_gecersiz_aralik | passed |
| test_program_gecersiz_km | passed |
| test_program_gecmis_kayit_yok | passed |
| test_program_gecmis_kayitlar | passed |
| test_program_kayit_kalici | passed |
| test_program_tekrar_ad_hata | passed |
| test_program_yapildi_kaydedildi | passed |
| test_tablolar_olusur | passed |
| test_yapildi_ayni_km_kabul | passed |
| test_yapildi_bilinmeyen_keyerror | passed |
| test_yapildi_eski_km_hata | passed |
| test_yapildi_km_sifir_kabul | passed |
| test_yapildi_negatif_km_hata | passed |
| test_yapildi_ondalik_km_hata | passed |
| test_yapildi_son_ve_sonraki | passed |

Run them locally from this folder: `python -m unittest -v test_bakim_db.py`.
