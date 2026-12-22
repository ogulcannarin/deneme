# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tekrar_kural.py`, the acceptance suite the task owner approved before any code was written (tsec382006ed65).
- Run: docker sandbox, `python -m unittest -v test_tekrar_kural.py`.
- Result: 58 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adet_atlananlari_sayar | passed |
| test_adet_bir | passed |
| test_adet_negatif_hata | passed |
| test_adet_sinir | passed |
| test_adet_uc_gun | passed |
| test_anlat_adet | passed |
| test_anlat_ay_adet | passed |
| test_anlat_ay_aralik | passed |
| test_anlat_birlesik | passed |
| test_anlat_bitis | passed |
| test_anlat_gun_aralik | passed |
| test_anlat_gunler | passed |
| test_anlat_hafta_aralik | passed |
| test_anlat_her_ay | passed |
| test_anlat_her_gun | passed |
| test_anlat_her_hafta | passed |
| test_anlat_tum_gunler | passed |
| test_aralik_bir_kabul | passed |
| test_aralik_iki_ve_buyuk_kabul | passed |
| test_aralik_negatif_hata | passed |
| test_aralik_sinir_sifir_hata | passed |
| test_aralik_tam_sayi_degil_hata | passed |
| test_atla_tarihleri_verilmez | passed |
| test_ay_adet_atla | passed |
| test_ay_aralik_uc | passed |
| test_ay_son_gun_kullanilir | passed |
| test_ay_yil_siniri | passed |
| test_baslangic_bitisten_sonra_bos | passed |
| test_bitis_dahil | passed |
| test_bitis_none_kabul | passed |
| test_bitis_tarih_degil_hata | passed |
| test_bitis_ve_adet_birlikte_hata | passed |
| test_gecerli_turler_kabul | passed |
| test_gecersiz_tur_valueerror | passed |
| test_gun_aralik_bir | passed |
| test_gun_her_aralik_gunde_bir | passed |
| test_gunler_aralik_siniri | passed |
| test_gunler_bos_her_turde_kabul | passed |
| test_gunler_siralama_ve_tekrar_kaldirma | passed |
| test_gunler_yalniz_haftada | passed |
| test_hafta_adet_atla | passed |
| test_hafta_aralik_hafta_atlar | passed |
| test_hafta_baslangic_gun_listede_degilse_etkinlik_degil | passed |
| test_hafta_bitis_dahil | passed |
| test_hafta_bos_gunler_baslangic_gunu | passed |
| test_hafta_gunler_baslangic_oncesi_sayilmaz | passed |
| test_hafta_pazartesi_baslar | passed |
| test_modul_adlari_ve_isimler | passed |
| test_ozellikler_okunur | passed |
| test_sinirsiz_uretici_liste_degil | passed |
| test_sonraki_atla_uygulanir | passed |
| test_sonraki_ay_son_gun | passed |
| test_sonraki_baslangic_oncesi_gun | passed |
| test_sonraki_bitis_sonrasi_none | passed |
| test_sonraki_gun_tam_gun_haric | passed |
| test_sonraki_hafta | passed |
| test_sonraki_yok_ise_none | passed |
| test_varsayilanlar | passed |

Run them locally from this folder: `python -m unittest -v test_tekrar_kural.py`.
