import unittest
from word_tally import top_words


class TopWordsTest(unittest.TestCase):
    def test_tek_kelime_sayilir(self):
        '''Metinde tek bir kelime varsa top_words("merhaba", 1) [("merhaba", 1)] döndürür.'''
        self.assertEqual(top_words('merhaba', 1), [('merhaba', 1)])

    def test_buyuk_kucuk_harf_birlesir(self):
        '''Büyük/küçük harf farkı olan aynı kelimeler birleşir: "Elma elma ELMA" için n=1 ile [("elma", 3)] döner.'''
        self.assertEqual(top_words('Elma elma ELMA', 1), [('elma', 3)])

    def test_sonuc_kucuk_harf(self):
        '''Döndürülen kelimeler küçük harfle yazılır: "Ankara" için sonuç [("ankara", 1)] olur.'''
        self.assertEqual(top_words('Ankara', 1), [('ankara', 1)])

    def test_ayrac_bosluk_noktalama(self):
        '''Boşluk, virgül, nokta ve ünlem ayraçtır: "ali, veli. ali!" için n=5 ile [("ali", 2), ("veli", 1)] döner.'''
        self.assertEqual(top_words('ali, veli. ali!', 5), [('ali', 2), ('veli', 1)])

    def test_rakam_ayrac(self):
        '''Rakamlar ayraçtır: "abc1def2ghi" için n=5 ile [("abc", 1), ("def", 1), ("ghi", 1)] döner.'''
        self.assertEqual(top_words('abc1def2ghi', 5), [('abc', 1), ('def', 1), ('ghi', 1)])

    def test_bitisik_harf_birlesir(self):
        '''Kesme işareti ayraçtır: "don't don" için n=5 ile [("don", 2), ("t", 1)] döner.'''
        self.assertEqual(top_words("don't don", 5), [('don', 2), ('t', 1)])

    def test_turkce_harfler(self):
        '''str.isalpha() doğru olan Türkçe harfler kelimenin parçasıdır: "şeker Şeker" için n=1 ile [("şeker", 2)] döner.'''
        self.assertEqual(top_words('şeker Şeker', 1), [('şeker', 2)])

    def test_coklu_sira_azalan(self):
        '''Sonuç sayıya göre azalan sıralanır: "a b b c c c" için n=3 ile [("c", 3), ("b", 2), ("a", 1)] döner.'''
        self.assertEqual(top_words('a b b c c c', 3), [('c', 3), ('b', 2), ('a', 1)])

    def test_esitlikte_alfabetik(self):
        '''Eşit sayıda geçen kelimeler alfabetik artan sıralanır: "pear apple mango" için n=3 ile [("apple", 1), ("mango", 1), ("pear", 1)] döner.'''
        self.assertEqual(top_words('pear apple mango', 3), [('apple', 1), ('mango', 1), ('pear', 1)])

    def test_esitlik_kesimde_alfabetik(self):
        '''n=1 iken eşitlikte alfabetik ilk kelime seçilir: "b a" için n=1 ile [("a", 1)] döner.'''
        self.assertEqual(top_words('b a', 1), [('a', 1)])

    def test_n_ile_kesilir(self):
        '''En sık n kelime döner: "a a b b c d" için n=2 ile [("a", 2), ("b", 2)] döner.'''
        self.assertEqual(top_words('a a b b c d', 2), [('a', 2), ('b', 2)])

    def test_n_tam_kelime_sayisi(self):
        '''Kelime sayısı tam n ise hepsi döner: "x y z" için n=3 ile üç giriş döner.'''
        self.assertEqual(top_words('x y z', 3), [('x', 1), ('y', 1), ('z', 1)])

    def test_n_fazla_hepsi(self):
        '''Kelime sayısı n\'den azsa hepsi döner: "x y" için n=10 ile [("x", 1), ("y", 1)] döner.'''
        self.assertEqual(top_words('x y', 10), [('x', 1), ('y', 1)])

    def test_n_bir_kabul(self):
        '''n=1 kabul edilir ve en sık kelimeyi döndürür: "x x y" için [("x", 2)] döner.'''
        self.assertEqual(top_words('x x y', 1), [('x', 2)])

    def test_n_sifir_hata(self):
        '''n=0 ise ValueError fırlatılır.'''
        with self.assertRaises(ValueError):
            top_words('x y', 0)

    def test_n_eksi_hata(self):
        '''n=-1 ise ValueError fırlatılır.'''
        with self.assertRaises(ValueError):
            top_words('x y', -1)

    def test_bos_metin(self):
        '''Boş metin için top_words("", 3) boş liste döner.'''
        self.assertEqual(top_words('', 3), [])

    def test_kelimesiz_metin(self):
        '''Harf içermeyen metin için top_words("123 !!! ?", 3) boş liste döner.'''
        self.assertEqual(top_words('123 !!! ?', 3), [])

    def test_donus_tipi(self):
        '''Sonuç bir liste olur ve her girişi (str, int) çifti olan bir tuple\'dır.'''
        result = top_words('bir iki bir', 2)
        self.assertIsInstance(result, list)
        for entry in result:
            self.assertIsInstance(entry, tuple)
            self.assertEqual(len(entry), 2)
            self.assertIsInstance(entry[0], str)
            self.assertIsInstance(entry[1], int)

    def test_sayi_ve_siralama_birlikte(self):
        '''Sayım, küçük harf birleşimi ve sıralama birlikte doğrudur: "Kedi köpek KEDİ? köpek kuş" için n=2 ile [("köpek", 2), ("kedi", 1)] döner.'''
        self.assertEqual(top_words('Kedi köpek KEDİ? köpek kuş', 2), [('köpek', 2), ('kedi', 1)])
