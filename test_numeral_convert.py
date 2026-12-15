import re
import unittest
from numeral_convert import to_roman, from_roman

CANON = re.compile(r'M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})')


class ToRomanTests(unittest.TestCase):
    def test_ornek_donusumler(self):
        """4 icin 'IV', 1994 icin 'MCMXCIV', 1 icin 'I' ve 3999 icin 'MMMCMXCIX' dondurur."""
        self.assertEqual(to_roman(4), 'IV')
        self.assertEqual(to_roman(1994), 'MCMXCIV')
        self.assertEqual(to_roman(1), 'I')
        self.assertEqual(to_roman(3999), 'MMMCMXCIX')

    def test_aralik_disi_valueerror(self):
        """0, -1 ve 4000 icin ValueError firlatilir."""
        for n in (0, -1, 4000):
            with self.assertRaises(ValueError):
                to_roman(n)

    def test_tum_aralik_kanonik(self):
        """1'den 3999'a kadar her tam sayi icin sonuc bos olmayan ve kanonik Roma rakami bicimindedir."""
        for n in range(1, 4000):
            s = to_roman(n)
            self.assertTrue(s, n)
            self.assertIsNotNone(CANON.fullmatch(s), (n, s))


class FromRomanTests(unittest.TestCase):
    def test_from_roman_ornekler(self):
        """'IV' icin 4, 'III' icin 3, 'MCMXCIV' icin 1994 ve 'MMMCMXCIX' icin 3999 dondurur."""
        self.assertEqual(from_roman('IV'), 4)
        self.assertEqual(from_roman('III'), 3)
        self.assertEqual(from_roman('MCMXCIV'), 1994)
        self.assertEqual(from_roman('MMMCMXCIX'), 3999)

    def test_from_roman_kanonik_olmayan_valueerror(self):
        """'IIII', 'IC', 'VX' ve 'XXXX' gibi kanonik olmayan yazimlar ValueError firlatir."""
        for s in ('IIII', 'IC', 'VX', 'XXXX'):
            with self.assertRaises(ValueError):
                from_roman(s)

    def test_from_roman_kucuk_harf_valueerror(self):
        """Kucuk harfli 'iv' ve 'mcmxciv' girdileri ValueError firlatir."""
        for s in ('iv', 'mcmxciv'):
            with self.assertRaises(ValueError):
                from_roman(s)

    def test_from_roman_bos_dize_valueerror(self):
        """Bos dize girdisi ValueError firlatir."""
        with self.assertRaises(ValueError):
            from_roman('')

    def test_round_trip_tum_degerler(self):
        """1'den 3999'a her n icin from_roman(to_roman(n)) degeri n'e esittir."""
        for n in range(1, 4000):
            self.assertEqual(from_roman(to_roman(n)), n)

    def test_to_roman_from_roman_geri_donus(self):
        """1'den 3999'a her n icin, s = to_roman(n) ise to_roman(from_roman(s)) degeri s'e esittir."""
        for n in range(1, 4000):
            s = to_roman(n)
            self.assertEqual(to_roman(from_roman(s)), s)


if __name__ == '__main__':
    unittest.main()
