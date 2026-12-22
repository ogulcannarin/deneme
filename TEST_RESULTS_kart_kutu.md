# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kart_kutu.py`, the acceptance suite the task owner approved before any code was written (tse2e512153434).
- Run: docker sandbox, `python -m unittest -v test_kart_kutu.py`.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python kart.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_anlam_bosluklu_birden_cok_kelime | passed |
| test_anlam_virgul_tek_anlam | passed |
| test_bozuk_metin | passed |
| test_bozuk_yapi | passed |
| test_calis_bos | passed |
| test_calis_dogru_kutu_artar | passed |
| test_calis_erken_bitis | passed |
| test_calis_kutu_bes_kalir | passed |
| test_calis_sonuc_sayisi | passed |
| test_calis_yanlis_kutu_bir | passed |
| test_dogru_bir_sonraki_kutu | passed |
| test_dogru_en_fazla_bes | passed |
| test_dogru_mu_bos_cevap | passed |
| test_dogru_mu_harf_ve_bosluk | passed |
| test_dogru_mu_virgul | passed |
| test_dogru_mu_yanlis | passed |
| test_dosya_yok_bos_liste | passed |
| test_ekle_ayni_kelime_hata | passed |
| test_ekle_kayit_sonraki_acilista | passed |
| test_kutu_sinir_disi_hata | passed |
| test_kutu_tam_sayi_degil_hata | passed |
| test_liste_bos | passed |
| test_liste_turkce_siralama | passed |
| test_sil_bulunamadi | passed |
| test_sil_siler | passed |
| test_sira_anahtari_turkce | passed |
| test_yanlis_kutu_bir | passed |

Run them locally from this folder: `python -m unittest -v test_kart_kutu.py`.
