import unittest
from isbn_check import is_valid_isbn13, check_digit


class IsbnCheckTest(unittest.TestCase):
    def test_tireli_gecerli_kod(self):
        '''Tireli geçerli ISBN-13 "978-0-306-40615-7" için True döner.'''
        self.assertIs(is_valid_isbn13('978-0-306-40615-7'), True)

    def test_tiresiz_gecerli_kod(self):
        '''Tiresiz geçerli ISBN-13 "9780306406157" için True döner.'''
        self.assertIs(is_valid_isbn13('9780306406157'), True)

    def test_ikinci_gecerli_kod(self):
        '''Geçerli ISBN-13 "9780134685991" için True döner.'''
        self.assertIs(is_valid_isbn13('9780134685991'), True)

    def test_hepsi_sifir_gecerli(self):
        '''Denetim toplamı 0 olan "0000000000000" kodu True döner (toplam 10'a tam bölünür).'''
        self.assertIs(is_valid_isbn13('0000000000000'), True)

    def test_yanlis_saglama_hanesi(self):
        '''Son hanesi yanlış olan "978-0-306-40615-6" için False döner.'''
        self.assertIs(is_valid_isbn13('978-0-306-40615-6'), False)

    def test_tek_hane_degisimi_gecersiz(self):
        '''Geçerli kodun ilk hanesi 9 yerine 8 yapılınca ("8780306406157") False döner.'''
        self.assertIs(is_valid_isbn13('8780306406157'), False)

    def test_tire_konumu_yok_sayilir(self):
        '''Tireler her konumda yok sayılır: "9-7-8-0-3-0-6-4-0-6-1-5-7" True döner.'''
        self.assertIs(is_valid_isbn13('9-7-8-0-3-0-6-4-0-6-1-5-7'), True)

    def test_ardisik_tireler_yok_sayilir(self):
        '''Ardışık tireler yok sayılır: "978--0306406157" True döner.'''
        self.assertIs(is_valid_isbn13('978--0306406157'), True)

    def test_sadece_tire_gecersiz(self):
        '''Yalnızca tirelerden oluşan "-------------" kodu, kalan kısım boş olduğu için False döner.'''
        self.assertIs(is_valid_isbn13('-------------'), False)

    def test_bos_metin_gecersiz(self):
        '''Boş metin "" için False döner.'''
        self.assertIs(is_valid_isbn13(''), False)

    def test_12_hane_gecersiz(self):
        '''Tire sonrası 12 rakamlı "978030640615" için False döner.'''
        self.assertIs(is_valid_isbn13('978030640615'), False)

    def test_14_hane_gecersiz(self):
        '''Tire sonrası 14 rakamlı "97803064061570" için False döner.'''
        self.assertIs(is_valid_isbn13('97803064061570'), False)

    def test_harf_iceren_kod_gecersiz(self):
        '''13 karakterli ama bir harf (X) içeren "97803064061X7" için False döner.'''
        self.assertIs(is_valid_isbn13('97803064061X7'), False)

    def test_bosluk_iceren_kod_gecersiz(self):
        '''Sonunda boşluk bulunan "9780306406157 " için True döner; boşluk yok sayılır.'''
        self.assertIs(is_valid_isbn13('9780306406157 '), True)

    def test_arapca_rakam_gecersiz(self):
        '''Son hanesi ASCII olmayan rakam (U+0667) olan kod için False döner; yalnız 0-9 kabul edilir.'''
        self.assertIs(is_valid_isbn13('978030640615\u0667'), False)

    def test_str_olmayan_girdi_false(self):
        '''None, int, bytes ve liste girdileri hata fırlatmadan False döner.'''
        self.assertIs(is_valid_isbn13(None), False)
        self.assertIs(is_valid_isbn13(9780306406157), False)
        self.assertIs(is_valid_isbn13(b'9780306406157'), False)
        self.assertIs(is_valid_isbn13(['9780306406157']), False)

    def test_hata_firlatmaz(self):
        '''Geçersiz ve sınır dışı girdilerde hiçbir istisna fırlatılmaz; sonuç bool'dur.'''
        for value in ['', '-', 'abc', '0' * 50, '\n', None, 0, 1.5]:
            result = is_valid_isbn13(value)
            self.assertIsInstance(result, bool)

    def test_bosluk_her_konumda_yok_sayilir(self):
        '''Boşluklar her konumda yok sayılır: "978 0 306 40615 7" True döner.'''
        self.assertIs(is_valid_isbn13('978 0 306 40615 7'), True)

    def test_bosluk_ve_tire_birlikte_yok_sayilir(self):
        '''Baştaki ve sondaki boşluklarla birlikte tireler de yok sayılır: " 978-0 306-40615-7 " True döner.'''
        self.assertIs(is_valid_isbn13(' 978-0 306-40615-7 '), True)

    def test_yanlis_saglama_bosluklu_gecersiz(self):
        '''Boşluklu ama yanlış sağlama hanesi olan "978 0 306 40615 6" False döner.'''
        self.assertIs(is_valid_isbn13('978 0 306 40615 6'), False)

    def test_tab_gecersiz(self):
        '''Sekme (tab) karakteri yok sayılmaz: "978030640615" ile "7" arasına tab konunca False döner.'''
        self.assertIs(is_valid_isbn13('978030640615\t7'), False)

    def test_yeni_satir_gecersiz(self):
        '''Sonunda satır sonu karakteri bulunan "9780306406157" kodu False döner.'''
        self.assertIs(is_valid_isbn13('9780306406157\n'), False)

    def test_check_digit_ornek(self):
        '''check_digit("978030640615") 7 döner.'''
        self.assertEqual(check_digit('978030640615'), 7)

    def test_check_digit_sifir_sonucu(self):
        '''check_digit("000000000000") 0 döner (ağırlıklı toplam 0).'''
        self.assertEqual(check_digit('000000000000'), 0)

    def test_check_digit_dokuz_sonucu(self):
        '''check_digit("100000000000") 9 döner (ağırlıklı toplam 1, 10 - 1 = 9).'''
        self.assertEqual(check_digit('100000000000'), 9)

    def test_check_digit_tam_sayi_doner(self):
        '''check_digit sonucu 0 ile 9 arasında bir int tir.'''
        result = check_digit('978030640615')
        self.assertIsInstance(result, int)
        self.assertTrue(0 <= result <= 9)

    def test_check_digit_kisa_girdi_hata(self):
        '''11 rakamlı girdi check_digit için ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            check_digit('97803064061')

    def test_check_digit_uzun_girdi_hata(self):
        '''13 rakamlı girdi check_digit için ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            check_digit('9780306406157')

    def test_check_digit_bos_girdi_hata(self):
        '''Boş metin check_digit için ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            check_digit('')

    def test_check_digit_harf_hata(self):
        '''Harf içeren 12 karakterli girdi check_digit için ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            check_digit('97803064061X')

    def test_check_digit_arapca_rakam_hata(self):
        '''ASCII olmayan rakam (U+0667) içeren 12 karakterli girdi check_digit için ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            check_digit('97803064061\u0667')

    def test_check_digit_round_trip(self):
        '''Her geçerli 12 rakamlı p için is_valid_isbn13(p + str(check_digit(p))) True döner.'''
        for prefix in ['978030640615', '000000000000', '100000000000', '978013468599', '123456789012']:
            code = prefix + str(check_digit(prefix))
            self.assertIs(is_valid_isbn13(code), True)


if __name__ == '__main__':
    unittest.main()
