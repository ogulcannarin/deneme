import unittest
from fractions import Fraction
from fraction_calc import evaluate


class FractionCalcTests(unittest.TestCase):
    def test_sonuc_kesir_tipinde(self):
        'evaluate("1/3") fractions.Fraction tipinde ve tam olarak Fraction(1, 3) degerinde olmali.'
        result = evaluate('1/3')
        self.assertIsInstance(result, Fraction)
        self.assertEqual(result, Fraction(1, 3))

    def test_tam_sayi_ve_islemler(self):
        'Tam sayi ifadesi evaluate("4") ile Fraction(4) degerini vermeli; "7-2" ile 5 olmali.'
        self.assertEqual(evaluate('4'), Fraction(4))
        self.assertEqual(evaluate('7-2'), Fraction(5))

    def test_tam_kesir_aritmetigi(self):
        'evaluate("1/3+1/6") tam olarak Fraction(1, 2) vermeli (ondalik yuvarlama olmamali).'
        self.assertEqual(evaluate('1/3+1/6'), Fraction(1, 2))

    def test_carpma_bolme_once_gelir(self):
        'evaluate("2+3*4") 14, evaluate("2*3+4") 10 vermeli; * oncelikli olmali.'
        self.assertEqual(evaluate('2+3*4'), Fraction(14))
        self.assertEqual(evaluate('2*3+4'), Fraction(10))

    def test_bolme_cikarmadan_once_gelir(self):
        'evaluate("10-6/3") 8 vermeli; / cikarmadan once uygulanmali.'
        self.assertEqual(evaluate('10-6/3'), Fraction(8))

    def test_ayni_oncelik_soldan_saga_bolme(self):
        'evaluate("8/4/2") 1 vermeli (soldan saga: (8/4)/2).'
        self.assertEqual(evaluate('8/4/2'), Fraction(1))

    def test_ayni_oncelik_soldan_saga_cikarma(self):
        'evaluate("10-4-3") 3 vermeli (soldan saga: (10-4)-3).'
        self.assertEqual(evaluate('10-4-3'), Fraction(3))

    def test_bosluklar_yok_sayilir(self):
        'Bosluklar yok sayilmali: evaluate(" 2 + 3 * 4 ") 14 vermeli.'
        self.assertEqual(evaluate(' 2 + 3 * 4 '), Fraction(14))

    def test_parantezler(self):
        'evaluate("(2+3)*4") 20 vermeli; parantez onceligi uygulanmali.'
        self.assertEqual(evaluate('(2+3)*4'), Fraction(20))

    def test_tekli_eksi(self):
        'Tekli eksi: evaluate("-3") -3, evaluate("-(2+1)") -3, evaluate("-3+5") 2 vermeli.'
        self.assertEqual(evaluate('-3'), Fraction(-3))
        self.assertEqual(evaluate('-(2+1)'), Fraction(-3))
        self.assertEqual(evaluate('-3+5'), Fraction(2))

    def test_sifira_bolme(self):
        'evaluate("1/0") ve evaluate("5/(2-2)") ZeroDivisionError fircatmali.'
        with self.assertRaises(ZeroDivisionError):
            evaluate('1/0')
        with self.assertRaises(ZeroDivisionError):
            evaluate('5/(2-2)')

    def test_bos_ifade(self):
        'Bos ifade evaluate("") ve sadece bosluktan olusan ifade ValueError fircatmali.'
        with self.assertRaises(ValueError):
            evaluate('')
        with self.assertRaises(ValueError):
            evaluate('   ')

    def test_dengesiz_parantez(self):
        'evaluate("(2+3") ve evaluate("2+3)") ValueError fircatmali.'
        with self.assertRaises(ValueError):
            evaluate('(2+3')
        with self.assertRaises(ValueError):
            evaluate('2+3)')

    def test_bilinmeyen_karakter(self):
        'evaluate("2$3") ValueError fircatmali; bilinmeyen karakter kabul edilmemeli.'
        with self.assertRaises(ValueError):
            evaluate('2$3')

    def test_eksik_islenen(self):
        'evaluate("2+") ve evaluate("*3") ValueError fircatmali; eksik islenen kabul edilmemeli.'
        with self.assertRaises(ValueError):
            evaluate('2+')
        with self.assertRaises(ValueError):
            evaluate('*3')


if __name__ == '__main__':
    unittest.main()
