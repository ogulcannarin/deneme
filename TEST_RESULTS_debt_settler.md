# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_debt_settler.py`, the acceptance suite the task owner approved before any code was written (ts65f0382dcf70).
- Run: docker sandbox, `python -m unittest -v test_debt_settler.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adim_sayisi_en_fazla_kisi_eksi_bir | passed |
| test_bakiyeler_esit_paya_ulasir | passed |
| test_bes_kisilik_adim_siniri | passed |
| test_bos_sozluk_bos_liste | passed |
| test_esit_odemelerde_odeme_yok | passed |
| test_her_tutar_pozitif_tam_sayi | passed |
| test_kalan_kurus_alfabetik_ilk_kisilere | passed |
| test_paylar_en_fazla_bir_kurus_farkli | passed |
| test_settle_liste_dondurur | passed |
| test_sifir_odeyen_katilimci_dahil | passed |
| test_tatil_ornegi_iki_kisi | passed |
| test_tek_kisi_bos | passed |
| test_toplam_korunur | passed |
| test_yedi_kisilik_buyuk_ornek | passed |

Run them locally from this folder: `python -m unittest -v test_debt_settler.py`.
