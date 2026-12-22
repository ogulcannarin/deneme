# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_paylas_hesap.py`, the acceptance suite the task owner approved before any code was written (ts78f18e2b692c).
- Run: docker sandbox, `python -m unittest -v test_paylas_hesap.py`.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python paylas.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_bakiye_ad_sirasi | passed |
| test_bakiye_arti_eksi | passed |
| test_bakiye_sifir | passed |
| test_bakiyeler_birikim | passed |
| test_bakiyeler_odeyen_bolusmede_degil | passed |
| test_bakiyeler_ornek | passed |
| test_bilinmeyen_komut | passed |
| test_cok_kelimeli_ad_ve_bosluk | passed |
| test_ekle_virgullu_tutar | passed |
| test_ekle_yeni_harcama_yazar | passed |
| test_gecersiz_tutar_hata | passed |
| test_kayit_yeniden_acilinca | passed |
| test_kurus_eksi_hata | passed |
| test_kurus_iki_hane_siniri | passed |
| test_kurus_ondalik_nokta | passed |
| test_kurus_ondalik_virgul | passed |
| test_kurus_sayi_olmayan_hata | passed |
| test_kurus_sifir_hata | passed |
| test_kurus_tam_sayi | passed |
| test_kurus_uc_ondalik_hata | passed |
| test_liste_bos | passed |
| test_liste_satiri | passed |
| test_numara_tekrar_kullanilmaz | passed |
| test_odeme_herkes_odesti | passed |
| test_odeme_satirlari | passed |
| test_odemeler_esitlik_alacakli | passed |
| test_odemeler_esitlik_borclu | passed |
| test_odemeler_herkes_sifir | passed |
| test_odemeler_ornek | passed |
| test_olmayan_numara_hata | passed |
| test_paylari_bol_artik | passed |
| test_paylari_bol_dagitim_sirasi | passed |
| test_paylari_bol_tek_kisi | passed |
| test_sil_sonra_liste_bos | passed |
| test_sil_yazar | passed |

Run them locally from this folder: `python -m unittest -v test_paylas_hesap.py`.
