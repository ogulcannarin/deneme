import unittest
from datetime import date, timedelta
from yas_hesabi import yas, sonraki_dogum_gunune_kalan


class YasTests(unittest.TestCase):
    def test_yas_tam_yil_ay_gun(self):
        '''yas(date(1990,5,15), date(2020,5,14)) (29,11,29) dondurur: tam yil, ay ve gun.'''
        self.assertEqual(yas(date(1990, 5, 15), date(2020, 5, 14)), (29, 11, 29))

    def test_yas_bir_gun_once_dogum_gunu(self):
        '''Dogum gununden bir gun once yas (29,11,29) olur; dogum gunu gunu yas bir artar.'''
        self.assertEqual(yas(date(1990, 5, 15), date(2020, 5, 15)), (30, 0, 0))

    def test_yas_ayni_gun_sifir(self):
        '''Dogum tarihi ile referans tarihi ayni ise yas (0,0,0) olur.'''
        self.assertEqual(yas(date(2000, 1, 1), date(2000, 1, 1)), (0, 0, 0))

    def test_yas_bir_gun_fark(self):
        '''2020-01-01 ile 2020-01-02 arasi yas (0,0,1) olur.'''
        self.assertEqual(yas(date(2020, 1, 1), date(2020, 1, 2)), (0, 0, 1))

    def test_yas_31_ocak_1_mart_ay_sonu_kirpma(self):
        '''31 Ocak dogumlu, referans 1 Mart: ay sayisi eklenen tarih ay sonuna kirpilir; yas (0,1,1) olur.'''
        self.assertEqual(yas(date(2023, 1, 31), date(2023, 3, 1)), (0, 1, 1))

    def test_yas_31_ocak_28_subat_ay_sonu(self):
        '''31 Ocak dogumlu, referans 28 Subat: yas (0,1,0) olur, ay sonuna kirpma ile bir ay tamamlanir.'''
        self.assertEqual(yas(date(2023, 1, 31), date(2023, 2, 28)), (0, 1, 0))

    def test_yas_31_ocak_31_mart(self):
        '''31 Ocak dogumlu, referans 31 Mart: yas (0,2,0) olur.'''
        self.assertEqual(yas(date(2023, 1, 31), date(2023, 3, 31)), (0, 2, 0))

    def test_yas_artik_yil_subat_sonu(self):
        '''31 Ocak 2024 dogumlu, referans 29 Subat 2024: yas (0,1,0) olur.'''
        self.assertEqual(yas(date(2024, 1, 31), date(2024, 2, 29)), (0, 1, 0))

    def test_yas_iki_keyfi_tarih_arasi(self):
        '''Bugunden bagimsiz: 2000-01-01 ile 2003-06-10 arasi yas (3,5,9) olur.'''
        self.assertEqual(yas(date(2000, 1, 1), date(2003, 6, 10)), (3, 5, 9))

    def test_yas_uzun_donem(self):
        '''1980-12-31 ile 2024-12-30 arasi yas (43,11,30) olur.'''
        self.assertEqual(yas(date(1980, 12, 31), date(2024, 12, 30)), (43, 11, 30))

    def test_yas_29_subat_mart_birinde(self):
        '''29 Subat dogumlu, 2023 (artik yil olmayan) referansta yas 1 Mart 2023'te artar: (23,0,0).'''
        self.assertEqual(yas(date(2000, 2, 29), date(2023, 3, 1)), (23, 0, 0))

    def test_yas_29_subat_mart_oncesi(self):
        '''29 Subat 2000 dogumlu, 28 Subat 2024 referansta yas (23,11,30) olur; ay eklemede 29 Subat dogum gunu ay sonuna kirpilir (Ocak 29), 1 Ocak'a dusmez.'''
        self.assertEqual(yas(date(2000, 2, 29), date(2024, 2, 28)), (23, 11, 30))

    def test_yas_varsayilan_bugun(self):
        '''Ikinci arguman verilmezse bugun kullanilir: bugun dogan kisinin yasi (0,0,0) olur.'''
        self.assertEqual(yas(date.today()), (0, 0, 0))

    def test_yas_gelecek_dogum_hata(self):
        '''Dogum tarihi referans tarihinden sonra ise yas ValueError verir.'''
        with self.assertRaises(ValueError):
            yas(date(2030, 1, 1), date(2020, 1, 1))

    def test_yas_varsayilan_gelecek_dogum_hata(self):
        '''Ikinci arguman verilmeyip dogum tarihi yarin ise yas ValueError verir.'''
        with self.assertRaises(ValueError):
            yas(date.today() + timedelta(days=1))


class SonrakiDogumGunuTests(unittest.TestCase):
    def test_sonraki_bir_gun_kala(self):
        '''1990-05-15 dogumlu, referans 2020-05-14: sonraki dogum gunune 1 gun kalir.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(1990, 5, 15), date(2020, 5, 14)), 1)

    def test_sonraki_dogum_gunu_gunu_sifir(self):
        '''Referans tarihi dogum gunu ise sonraki dogum gunune kalan gun sayisi 0 olur.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(1990, 5, 15), date(2020, 5, 15)), 0)

    def test_sonraki_bir_gun_sonra(self):
        '''Dogum gununden bir gun sonra sonraki dogum gunune 364 gun kalir (2020 Mayis-2021 Mayis).'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(1990, 5, 15), date(2020, 5, 16)), 364)

    def test_sonraki_iki_keyfi_tarih_arasi(self):
        '''Bugunden bagimsiz: 2000-01-01 dogumlu, 2003-06-10 referansta sonraki dogum gunune 205 gun kalir.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(2000, 1, 1), date(2003, 6, 10)), 205)

    def test_sonraki_29_subat_mart_birinde(self):
        '''29 Subat dogumlu, 28 Subat 2023 referansta dogum gunu 1 Mart 2023 oldugu icin 1 gun kalir.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(2000, 2, 29), date(2023, 2, 28)), 1)

    def test_sonraki_29_subat_artik_yil_gunu(self):
        '''29 Subat dogumlu, referans 29 Subat 2024 (artik yil) ise sonraki dogum gunune 0 gun kalir.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(2000, 2, 29), date(2024, 2, 29)), 0)

    def test_sonraki_29_subat_artik_yil_sonrasi(self):
        '''29 Subat dogumlu, referans 1 Mart 2024 ise sonraki dogum gunune 365 gun kalir (1 Mart 2025).'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date(2000, 2, 29), date(2024, 3, 1)), 365)

    def test_sonraki_varsayilan_bugun(self):
        '''Ikinci arguman verilmezse bugun kullanilir: bugun dogan kisi icin kalan gun 0 olur.'''
        self.assertEqual(sonraki_dogum_gunune_kalan(date.today()), 0)

    def test_sonraki_gelecek_dogum_hata(self):
        '''Dogum tarihi referans tarihinden sonra ise sonraki_dogum_gunune_kalan ValueError verir.'''
        with self.assertRaises(ValueError):
            sonraki_dogum_gunune_kalan(date(2030, 1, 1), date(2020, 1, 1))

    def test_sonraki_varsayilan_gelecek_dogum_hata(self):
        '''Ikinci arguman verilmeyip dogum tarihi yarin ise sonraki_dogum_gunune_kalan ValueError verir.'''
        with self.assertRaises(ValueError):
            sonraki_dogum_gunune_kalan(date.today() + timedelta(days=1))


if __name__ == '__main__':
    unittest.main()
