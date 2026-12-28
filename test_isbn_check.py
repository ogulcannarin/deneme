import unittest
from isbn_check import is_valid_isbn13, is_valid_isbn10, isbn10_to_isbn13, recover_isbn13, find_isbns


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
        '''Sonunda boşluk bulunan "9780306406157 " için False döner; boşluk tire değildir.'''
        self.assertIs(is_valid_isbn13('9780306406157 '), False)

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

    def test_gecerli_isbn10_kabul(self):
        '''Tireli geçerli ISBN-10 "0-306-40615-2" için True döner (denetim toplamı 132, 11'e tam bölünür).'''
        self.assertIs(is_valid_isbn10('0-306-40615-2'), True)

    def test_tiresiz_isbn10_kabul(self):
        '''Tiresiz geçerli ISBN-10 "0306406152" için True döner.'''
        self.assertIs(is_valid_isbn10('0306406152'), True)

    def test_son_hane_x_kabul(self):
        '''Son karakteri X (değer 10) olan geçerli "080442957X" için True döner.'''
        self.assertIs(is_valid_isbn10('080442957X'), True)

    def test_yanlis_saglama_basamagi_red(self):
        '''Denetim basamağı yanlış olan ISBN-10 "0306406153" için False döner.'''
        self.assertIs(is_valid_isbn10('0306406153'), False)

    def test_x_yanlis_saglama_red(self):
        '''Son karakteri X olup denetim toplamı tutmayan "080442958X" için False döner.'''
        self.assertIs(is_valid_isbn10('080442958X'), False)

    def test_x_son_olmayan_konum_red(self):
        '''X yalnızca son karakter olabilir: "X306406152" için False döner.'''
        self.assertIs(is_valid_isbn10('X306406152'), False)

    def test_isbn10_uzunluk_red(self):
        '''9 veya 11 karakterli kodlar ve 13 haneli "9780306406157" için False döner.'''
        self.assertIs(is_valid_isbn10('030640615'), False)
        self.assertIs(is_valid_isbn10('03064061522'), False)
        self.assertIs(is_valid_isbn10('9780306406157'), False)

    def test_isbn10_harf_bosluk_red(self):
        '''Son karakteri harf olan "030640615A" ve boşluk içeren "0306406 152" için False döner.'''
        self.assertIs(is_valid_isbn10('030640615A'), False)
        self.assertIs(is_valid_isbn10('0306406 152'), False)

    def test_isbn10_arapca_rakam_red(self):
        '''Son hanesi ASCII olmayan rakam (U+0667) olan ISBN-10 için False döner.'''
        self.assertIs(is_valid_isbn10('030640615\u0667'), False)

    def test_isbn10_bos_metin_red(self):
        '''Boş metin ve yalnızca tirelerden oluşan kod için False döner.'''
        self.assertIs(is_valid_isbn10(''), False)
        self.assertIs(is_valid_isbn10('----------'), False)

    def test_tire_konumu_isbn10(self):
        '''ISBN-10'da tireler her konumda yok sayılır: "0-3-0-6-4-0-6-1-5-2" True döner.'''
        self.assertIs(is_valid_isbn10('0-3-0-6-4-0-6-1-5-2'), True)

    def test_isbn13_girdi_isbn10_red(self):
        '''ISBN-13 olan "9780306406157" ISBN-10 olarak False döner.'''
        self.assertIs(is_valid_isbn10('9780306406157'), False)

    def test_donusum_ornek(self):
        '''Geçerli ISBN-10 "0306406152" için sonuç "9780306406157" olur (978 öneki, yeni denetim hanesi).'''
        self.assertEqual(isbn10_to_isbn13('0306406152'), '9780306406157')

    def test_donusum_tireli_girdi(self):
        '''Tireli "0-306-40615-2" girdisi de "9780306406157" üretir; sonuçta tire yoktur.'''
        self.assertEqual(isbn10_to_isbn13('0-306-40615-2'), '9780306406157')

    def test_donusum_x_ile(self):
        '''Son karakteri X olan "080442957X" için sonuç tiresiz "9780804429573" olur.'''
        self.assertEqual(isbn10_to_isbn13('080442957X'), '9780804429573')

    def test_donusum_sifir_saglama(self):
        '''Yeni denetim hanesi 0 çıkan "0000000043" için sonuç "9780000000040" olur.'''
        self.assertEqual(isbn10_to_isbn13('0000000043'), '9780000000040')

    def test_donusum_13_hane_gecerli(self):
        '''Dönüşüm sonucu 13 rakamlı, 978 ile başlar ve is_valid_isbn13 ile geçerlidir.'''
        result = isbn10_to_isbn13('0306406152')
        self.assertEqual(len(result), 13)
        self.assertTrue(result.isdigit())
        self.assertTrue(result.startswith('978'))
        self.assertIs(is_valid_isbn13(result), True)

    def test_gecersiz_isbn10_donusum_valueerror(self):
        '''Geçersiz ISBN-10 girdileri (yanlış denetim hanesi, kısa, X konumu hatalı, 13 haneli) ValueError fırlatır.'''
        for bad in ['0306406153', '030640615', 'X306406152', '', '9780306406157']:
            with self.assertRaises(ValueError):
                isbn10_to_isbn13(bad)

    def test_kurtarma_son_hane(self):
        '''recover_isbn13('978030640615?') okunmayan son haneyi 7 yapıp '9780306406157' döndürür.'''
        self.assertEqual(recover_isbn13('978030640615?'), '9780306406157')

    def test_kurtarma_ilk_hane(self):
        '''recover_isbn13('?780306406157') ilk haneyi 9 yapıp '9780306406157' döndürür.'''
        self.assertEqual(recover_isbn13('?780306406157'), '9780306406157')

    def test_kurtarma_orta_hane(self):
        '''recover_isbn13('97?0306406157') ortadaki haneyi 8 yapıp '9780306406157' döndürür.'''
        self.assertEqual(recover_isbn13('97?0306406157'), '9780306406157')

    def test_kurtarma_sifir_hane(self):
        '''recover_isbn13('000000000000?') okunmayan haneyi 0 yapıp '0000000000000' döndürür.'''
        self.assertEqual(recover_isbn13('000000000000?'), '0000000000000')

    def test_kurtarma_tireli_girdi(self):
        '''Tireli girdi '978-0-306-40615-?' için sonuç tiresiz '9780306406157' olur; tireler yok sayılır.'''
        self.assertEqual(recover_isbn13('978-0-306-40615-?'), '9780306406157')

    def test_kurtarma_her_konumda_tire(self):
        '''Tireler her konumda yok sayılır: '9-7-8-0-3-0-6-4-0-6-1-5-?' için sonuç '9780306406157' olur.'''
        self.assertEqual(recover_isbn13('9-7-8-0-3-0-6-4-0-6-1-5-?'), '9780306406157')

    def test_kurtarma_duz_13_hane(self):
        '''recover_isbn13 sonucu tiresiz, tam 13 rakamlı bir metindir.'''
        result = recover_isbn13('978-0-306-40615-?')
        self.assertEqual(len(result), 13)
        self.assertTrue(result.isdigit())
        self.assertNotIn('-', result)

    def test_kurtarma_gecerli_sonuc(self):
        '''recover_isbn13 sonucu her girdi için is_valid_isbn13 ile True döner.'''
        for code in ['978030640615?', '?780306406157', '97?0306406157', '000000000000?', '9-7-8-0-3-0-6-4-0-6-1-5-?']:
            self.assertIs(is_valid_isbn13(recover_isbn13(code)), True)

    def test_soru_isareti_gecersiz(self):
        '''is_valid_isbn13 '?' içeren '978030640615?' için False döner; kurtarma bu davranışı değiştirmez.'''
        self.assertIs(is_valid_isbn13('978030640615?'), False)


class FindIsbnsTest(unittest.TestCase):
    def test_bul_karisik_sirali(self):
        '''Metindeki geçerli ISBN-13 ve ISBN-10 kodları geçtikleri sırayla listelenir: ['978-0-306-40615-7', '0306406152'].'''
        text = 'Kitap 978-0-306-40615-7 ve 0306406152 ile ilgili'
        self.assertEqual(find_isbns(text), ['978-0-306-40615-7', '0306406152'])

    def test_bul_tireler_korunur(self):
        '''Bulunan kod metinde yazıldığı gibi, tireleri korunarak döner: '0-306-40615-2' sonuçta '0-306-40615-2' olur.'''
        self.assertEqual(find_isbns('Kod 0-306-40615-2 burada'), ['0-306-40615-2'])

    def test_bul_isbn_yok_bos_liste(self):
        '''Geçerli ISBN içermeyen metin için boş liste [] döner.'''
        self.assertEqual(find_isbns('Bu metinde kod yok.'), [])

    def test_bul_bos_metin(self):
        '''Boş metin için boş liste [] döner.'''
        self.assertEqual(find_isbns(''), [])

    def test_bul_gecersiz_13_atlanir(self):
        '''Denetim hanesi yanlış olan '978-0-306-40615-6' listelenmez; sonuç [] olur.'''
        self.assertEqual(find_isbns('Hata 978-0-306-40615-6 burada'), [])

    def test_bul_gecersiz_10_atlanir(self):
        '''Denetim hanesi yanlış olan '0306406153' listelenmez; sonuç [] olur.'''
        self.assertEqual(find_isbns('Hata 0306406153 burada'), [])

    def test_bul_buyuk_x_kabul(self):
        '''Son karakteri büyük X olan geçerli '080442957X' metinde bulunur ve X ile listelenir.'''
        self.assertEqual(find_isbns('Kod 080442957X burada'), ['080442957X'])

    def test_bul_kucuk_x_kabul_edilmez(self):
        '''Son karakteri küçük x olan '080442957x' geçerli sayılmaz; sonuç [] olur.'''
        self.assertEqual(find_isbns('Kod 080442957x burada'), [])

    def test_bul_tekrar_her_gecis(self):
        '''Aynı geçerli ISBN iki kez geçerse her geçiş ayrı ayrı, sırayla listelenir: ['0306406152', '0306406152'].'''
        self.assertEqual(find_isbns('0306406152 ve 0306406152'), ['0306406152', '0306406152'])

    def test_bul_bosluklu_rakamlar_atlanir(self):
        '''Aralarında boşluk bulunan rakamlar tek bir ISBN oluşturmaz; '978 0 306 40615 7' için sonuç [] olur.'''
        self.assertEqual(find_isbns('978 0 306 40615 7'), [])

    def test_bul_noktalama_ayrac(self):
        '''Virgül ve nokta ISBN'yi sınırlar: '0306406152, 0-306-40615-2.' metninde iki kod ['0306406152', '0-306-40615-2'] olarak bulunur.'''
        self.assertEqual(find_isbns('0306406152, 0-306-40615-2.'), ['0306406152', '0-306-40615-2'])

    def test_bul_tek_isbn_metin_basi_sonu(self):
        '''Metin yalnızca '0306406152' ise sonuç ['0306406152'] olur.'''
        self.assertEqual(find_isbns('0306406152'), ['0306406152'])

    def test_bul_uzun_metin(self):
        '''Yaklaşık 10000 karakterlik metinde iki geçerli ISBN de bulunur ve sırayla ['978-0-306-40615-7', '0306406152'] döner.'''
        text = ('metin ' * 3000) + '978-0-306-40615-7 ' + ('kelime ' * 3000) + '0306406152 ' + ('x' * 20)
        self.assertGreater(len(text), 10000)
        self.assertEqual(find_isbns(text), ['978-0-306-40615-7', '0306406152'])


if __name__ == '__main__':
    unittest.main()
