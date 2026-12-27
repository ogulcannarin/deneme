# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_yas_hesabi.py`, the acceptance suite the task owner approved before any code was written (ts9ded15736afe).
- Run: docker sandbox, `python -m unittest -v test_yas_hesabi.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_sonraki_29_subat_artik_yil_gunu | passed |
| test_sonraki_29_subat_artik_yil_sonrasi | passed |
| test_sonraki_29_subat_mart_birinde | passed |
| test_sonraki_bir_gun_kala | passed |
| test_sonraki_bir_gun_sonra | passed |
| test_sonraki_dogum_gunu_gunu_sifir | passed |
| test_sonraki_gelecek_dogum_hata | passed |
| test_sonraki_iki_keyfi_tarih_arasi | passed |
| test_sonraki_varsayilan_bugun | passed |
| test_sonraki_varsayilan_gelecek_dogum_hata | passed |
| test_yas_29_subat_mart_birinde | passed |
| test_yas_29_subat_mart_oncesi | passed |
| test_yas_31_ocak_1_mart_ay_sonu_kirpma | passed |
| test_yas_31_ocak_28_subat_ay_sonu | passed |
| test_yas_31_ocak_31_mart | passed |
| test_yas_artik_yil_subat_sonu | passed |
| test_yas_ayni_gun_sifir | passed |
| test_yas_bir_gun_fark | passed |
| test_yas_bir_gun_once_dogum_gunu | passed |
| test_yas_gelecek_dogum_hata | passed |
| test_yas_iki_keyfi_tarih_arasi | passed |
| test_yas_tam_yil_ay_gun | passed |
| test_yas_uzun_donem | passed |
| test_yas_varsayilan_bugun | passed |
| test_yas_varsayilan_gelecek_dogum_hata | passed |

Run them locally from this folder: `python -m unittest -v test_yas_hesabi.py`.
