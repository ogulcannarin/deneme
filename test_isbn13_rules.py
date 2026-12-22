import unittest
from isbn13_rules import is_valid_isbn13


class TestIsValidIsbn13(unittest.TestCase):
    def test_gecerli_tireli_kod_true(self):
        """978-0-306-40615-7 (agirlikli toplam 100) icin True dondurur."""
        self.assertIs(is_valid_isbn13('978-0-306-40615-7'), True)

    def test_gecerli_tiresiz_kod_true(self):
        """Tiresiz 9780306406157 (agirlikli toplam 100) icin True dondurur."""
        self.assertIs(is_valid_isbn13('9780306406157'), True)

    def test_tire_her_konumda_yok_sayilir(self):
        """Tireler her konumda yok sayilir: 9-7-8-0-3-0-6-4-0-6-1-5-7 icin True dondurur."""
        self.assertIs(is_valid_isbn13('9-7-8-0-3-0-6-4-0-6-1-5-7'), True)

    def test_yanlis_sagalama_false(self):
        """978-0-306-40615-8 (agirlikli toplam 101, 10'a bolunmez) icin False dondurur."""
        self.assertIs(is_valid_isbn13('978-0-306-40615-8'), False)

    def test_sifir_kod_gecerli(self):
        """13 sifirdan olusan kod (toplam 0, 10'a tam bolunur) icin True dondurur."""
        self.assertIs(is_valid_isbn13('0000000000000'), True)

    def test_12_hane_false(self):
        """Tire sonrasi 12 haneli kod (978030640615) icin False dondurur."""
        self.assertIs(is_valid_isbn13('978030640615'), False)

    def test_14_hane_false(self):
        """Tire sonrasi 14 haneli kod (97803064061570) icin False dondurur."""
        self.assertIs(is_valid_isbn13('97803064061570'), False)

    def test_harf_iceren_false(self):
        """13 karakterli ama bir harf (X) iceren 97803064061X7 icin False dondurur."""
        self.assertIs(is_valid_isbn13('97803064061X7'), False)

    def test_bos_metin_false(self):
        """Bos metin icin False dondurur."""
        self.assertIs(is_valid_isbn13(''), False)

    def test_yalniz_tire_false(self):
        """Tirelerden olusan kod (tire sonrasi 0 hane) icin False dondurur."""
        self.assertIs(is_valid_isbn13('-------------'), False)

    def test_hata_firlatmaz(self):
        """Gecersiz tiplerde (None, int, liste) hata firlatmadan False dondurur."""
        for value in (None, 9780306406157, []):
            with self.subTest(value=value):
                self.assertIs(is_valid_isbn13(value), False)
