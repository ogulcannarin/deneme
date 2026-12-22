# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_yapilacak_defter.py`, the acceptance suite the task owner approved before any code was written (ts7d3d8b3814a2).
- Run: docker sandbox, `python -m unittest -v test_yapilacak_defter.py`.
- Result: 43 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python yapilacak.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_bilinmeyen_komut_hata | passed |
| test_bitir_isaretler | passed |
| test_bitir_isaretler_program | passed |
| test_bitir_olmayan_keyerror | passed |
| test_bitir_zaten_bitmis_hata | passed |
| test_bitir_zaten_bitmis_valueerror | passed |
| test_bos_satirlar_atlanir | passed |
| test_cik_ile_normal_kapanir | passed |
| test_ekle_birden_cok_kelime | passed |
| test_ekle_bos_metin_valueerror | passed |
| test_ekle_dis_bosluk_kirpilir_ic_bosluk_korunur | passed |
| test_geri_art_arda_eski_islemleri_geri_alir | passed |
| test_geri_art_arda_program | passed |
| test_geri_bitirmeyi_acar | passed |
| test_geri_bitirmeyi_acar_program | passed |
| test_geri_bos_hata | passed |
| test_geri_bossa_valueerror | passed |
| test_geri_ekleme_isi_kaldirir | passed |
| test_geri_ekleme_numara_tekrar_kullanilmaz | passed |
| test_geri_eklemede_numara_tekrar_kullanilmaz_program | passed |
| test_geri_gecmisi_yeniden_acilista_bos | passed |
| test_geri_silmeyi_geri_getirir | passed |
| test_geri_silmeyi_geri_getirir_program | passed |
| test_geri_son_islemi_alir | passed |
| test_girdi_bitince_kapanir | passed |
| test_hata_sonra_devam | passed |
| test_isler_bossa_bos_liste | passed |
| test_isler_json_yazilir | passed |
| test_isler_numara_sirasiyla_doner | passed |
| test_kurucu_kayitli_isleri_yukler | passed |
| test_liste_bossa_is_yok | passed |
| test_liste_yeniden_acilista_korunur | passed |
| test_metin_gerekli_hata | passed |
| test_numara_1den_baslar | passed |
| test_numara_gerekli_hata | passed |
| test_numara_yeniden_acilista_devam_eder | passed |
| test_olmayan_numara_hata | passed |
| test_sil_olmayan_keyerror | passed |
| test_sil_program | passed |
| test_sil_siler | passed |
| test_silinen_numara_tekrar_kullanilmaz | passed |
| test_silinen_numara_tekrar_kullanilmaz_program | passed |
| test_sonraki_no_bir_sonraki_numaradir | passed |

Run them locally from this folder: `python -m unittest -v test_yapilacak_defter.py`.
