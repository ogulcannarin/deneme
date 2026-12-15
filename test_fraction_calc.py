import unittest
from fractions import Fraction
from fraction_calc import evaluate


class EvaluateTests(unittest.TestCase):
    def test_tam_sayi_toplami_kesir_doner(self):
        '1+2 ifadesi Fraction(3) degerini Fraction turu ile dondurur.'
        result = evaluate('1+2')
        self.assertIsInstance(result, Fraction)
        self.assertEqual(result, Fraction(3))

    def test_bolme_tam_kesir_doner(self):
        '1/3 ifadesi tam olarak Fraction(1, 3) dondurur.'
        self.assertEqual(evaluate('1/3'), Fraction(1, 3))

    def test_carpma_ve_cikarma(self):
        '2-5 sonucu -3, 4*6 sonucu 24 olarak hesaplanir.'
        self.assertEqual(evaluate('2-5'), Fraction(-3))
        self.assertEqual(evaluate('4*6'), Fraction(24))

    def test_carpma_bolme_oncelik(self):
        '2+3*4 sonucu 14, 8-6/3 sonucu 6 olur; * ve / once uygulanir.'
        self.assertEqual(evaluate('2+3*4'), Fraction(14))
        self.assertEqual(evaluate('8-6/3'), Fraction(6))

    def test_ayni_oncelik_soldan_saga(self):
        '8/4/2 sonucu 1 ve 10-4-3 sonucu 3 olur; ayni oncelik soldan saga degerlendirilir.'
        self.assertEqual(evaluate('8/4/2'), Fraction(1))
        self.assertEqual(evaluate('10-4-3'), Fraction(3))

    def test_parantez_gruplama(self):
        '(2+3)*4 ifadesi parantez icini once hesaplayarak 20 verir.'
        self.assertEqual(evaluate('(2+3)*4'), Fraction(20))

    def test_tekli_eksi(self):
        '-3 sonucu -3, -(2+1) sonucu -3 ve -3+5 sonucu 2 olur.'
        self.assertEqual(evaluate('-3'), Fraction(-3))
        self.assertEqual(evaluate('-(2+1)'), Fraction(-3))
        self.assertEqual(evaluate('-3+5'), Fraction(2))

    def test_bosluk_yok_sayilir(self):
        'Bosluklar yok sayilir: " 1 + 2 * 3 " ifadesi 7 verir.'
        self.assertEqual(evaluate(' 1 + 2 * 3 '), Fraction(7))

    def test_kesin_toplam_tam_kesir(self):
        '1/3+1/3+1/3 ifadesi tam olarak Fraction(1) dondurur; ondalik yuvarlama olmaz.'
        result = evaluate('1/3+1/3+1/3')
        self.assertIsInstance(result, Fraction)
        self.assertEqual(result, Fraction(1))

    def test_sifira_bolme_hatasi(self):
        'Sifira bolme 1/0 ve 1/(2-2) icin ZeroDivisionError firlatir.'
        with self.assertRaises(ZeroDivisionError):
            evaluate('1/0')
        with self.assertRaises(ZeroDivisionError):
            evaluate('1/(2-2)')

    def test_bos_ifade_hatasi(self):
        'Bos ifade "" ve yalnizca bosluklardan olusan ifade ValueError firlatir.'
        with self.assertRaises(ValueError):
            evaluate('')
        with self.assertRaises(ValueError):
            evaluate('   ')

    def test_dengesiz_parantez_hatasi(self):
        'Dengesiz parantezler (1+2 ve 1+2) icin ValueError firlatir.'
        with self.assertRaises(ValueError):
            evaluate('(1+2')
        with self.assertRaises(ValueError):
            evaluate('1+2)')

    def test_bilinmeyen_karakter_hatasi(self):
        'Desteklenmeyen karakterler (2a ve 1.5) icin ValueError firlatir.'
        with self.assertRaises(ValueError):
            evaluate('2a')
        with self.assertRaises(ValueError):
            evaluate('1.5')

    def test_eksik_islenen_hatasi(self):
        'Eksik islenen iceren 2+ ve *3 ifadeleri ValueError firlatir.'
        with self.assertRaises(ValueError):
            evaluate('2+')
        with self.assertRaises(ValueError):
            evaluate('*3')
