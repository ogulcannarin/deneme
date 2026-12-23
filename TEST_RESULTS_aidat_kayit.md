# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_aidat_kayit.py`, the acceptance suite the task owner approved before any code was written (tsa059c03058aa).
- Run: docker sandbox, `python -m unittest -v test_aidat_kayit.py`.
- Result: 45 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python aidat.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_aidat_belirle_ay_sinirlari_kabul | passed |
| test_aidat_belirle_gecersiz_ay_valueerror | passed |
| test_aidat_belirle_gecersiz_tutar_valueerror | passed |
| test_aidat_belirle_tekrar_valueerror | passed |
| test_aidat_belirle_tutar_bir_kabul | passed |
| test_borc_bilinmeyen_daire_keyerror | passed |
| test_borc_eskiden_yeniye_sirali | passed |
| test_borc_odenen_ay_listede_yok | passed |
| test_borc_sonradan_eklenen_daire_eski_aylari_borclu | passed |
| test_daire_ekle_negatif_valueerror | passed |
| test_daire_ekle_sifir_valueerror | passed |
| test_daire_ekle_tekrar_valueerror | passed |
| test_daire_ekle_yeni_daire_borcsuz | passed |
| test_ode_bilinmeyen_daire_keyerror | passed |
| test_ode_gecersiz_tutar_valueerror | passed |
| test_ode_kalan_doner | passed |
| test_ode_kalandan_fazla_valueerror | passed |
| test_ode_parcali_odemeler_toplanir | passed |
| test_ode_tam_odeme_sifir_doner | passed |
| test_ode_tanimsiz_ay_daire_once_keyerror | passed |
| test_ode_tanimsiz_ay_keyerror | passed |
| test_ozet_aylar_birbirinden_bagimsiz | passed |
| test_ozet_odenmemis_tum_daireler_borclu | passed |
| test_ozet_tanimsiz_ay_keyerror | passed |
| test_ozet_toplanan_ve_kalan | passed |
| test_program_aidat_belirlenmemis_ode | passed |
| test_program_aidat_belirlenmemis_ozet | passed |
| test_program_aidat_belirler | passed |
| test_program_aidat_sifir_hata | passed |
| test_program_bilinmeyen_daire_borc | passed |
| test_program_bilinmeyen_daire_ode | passed |
| test_program_borc_listeler | passed |
| test_program_borc_yok | passed |
| test_program_daire_ekler | passed |
| test_program_daire_tekrar_hata | passed |
| test_program_eksik_arguman_hata | passed |
| test_program_gecersiz_ay_hata | passed |
| test_program_gecersiz_daire_hata | passed |
| test_program_hatali_odeme_kayit_degismez | passed |
| test_program_kalan_gosterir | passed |
| test_program_kayit_kalici | passed |
| test_program_odeme_tamamlaninca_odendi | passed |
| test_program_ondalik_tutar_hata | passed |
| test_program_ozet | passed |
| test_program_sonradan_daire_borclu | passed |

Run them locally from this folder: `python -m unittest -v test_aidat_kayit.py`.
