# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kredi_plani.py`, the acceptance suite the task owner approved before any code was written (tsad5d2f69f4bb).
- Run: docker sandbox, `python -m unittest -v test_kredi_plani.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_anahtarlar_ve_sira | passed |
| test_anapara_taksit_eksi_faiz | passed |
| test_anapara_toplami_tutara_esit | passed |
| test_buyuk_plan_tutarli | passed |
| test_faiz_kalan_borc_x_oran | passed |
| test_kalan_borc_anapara_kadar_azalir | passed |
| test_kurus_iki_ondalik | passed |
| test_modul_duzeyi_fonksiyon_degeri | passed |
| test_oran_kesir_olarak_yorumlanir | passed |
| test_satir_sayisi_ay_sayisina_esit | passed |
| test_son_kalan_tam_sifir | passed |
| test_son_taksit_disindakiler_esit | passed |
| test_taksit_annuiteye_esit | passed |
| test_tek_ay_plani | passed |
| test_tutarlar_decimal | passed |
| test_yarim_kurus_yukari_yuvarlanir | passed |

Run them locally from this folder: `python -m unittest -v test_kredi_plani.py`.
