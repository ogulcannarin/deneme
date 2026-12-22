import string
import unittest
from random_text_maker import generate_password
from program_runner import run_program

LETTERS = set(string.ascii_letters)
DIGITS = set(string.digits)
SYMBOLS = set(string.punctuation)


class GenerateTextTest(unittest.TestCase):
    def test_length_one_is_exact(self):
        'Uzunluk 1 ile uretilen sifre, ek karakterler kapaliyken de acikken de, tam 1 karakter olur.'
        self.assertEqual(len(generate_password(1, False)), 1)
        self.assertEqual(len(generate_password(1, True)), 1)

    def test_length_twenty_is_exact(self):
        'Uzunluk 20 ile uretilen sifre, ek karakterler kapaliyken de acikken de, tam 20 karakter olur.'
        self.assertEqual(len(generate_password(20, False)), 20)
        self.assertEqual(len(generate_password(20, True)), 20)

    def test_length_hundred_is_exact(self):
        'Uzunluk 100 ile uretilen sifre, ek karakterler kapaliyken de acikken de, tam 100 karakter olur.'
        self.assertEqual(len(generate_password(100, False)), 100)
        self.assertEqual(len(generate_password(100, True)), 100)

    def test_length_zero_rejected(self):
        'Uzunluk 0 verildiginde ValueError firlatilir.'
        with self.assertRaises(ValueError):
            generate_password(0, True)

    def test_length_negative_rejected(self):
        'Uzunluk -1 verildiginde ValueError firlatilir.'
        with self.assertRaises(ValueError):
            generate_password(-1, False)

    def test_letters_only_when_extras_off(self):
        'Ek karakterler kapaliyken 200 uzunlukta sifre yalnizca ASCII harflerden olusur ve tam 200 karakterdir.'
        text = generate_password(200, False)
        self.assertEqual(len(text), 200)
        self.assertTrue(set(text) <= LETTERS)

    def test_no_digit_or_symbol_when_off(self):
        'Ek karakterler kapaliyken 500 uzunlukta sifrede hicbir rakam veya string.punctuation sembolu bulunmaz.'
        text = generate_password(500, False)
        self.assertFalse(set(text) & DIGITS)
        self.assertFalse(set(text) & SYMBOLS)

    def test_digits_appear_when_on(self):
        'Ek karakterler acikken 500 uzunlukta bir sifrede en az bir rakam gorunur.'
        text = generate_password(500, True)
        self.assertEqual(len(text), 500)
        self.assertTrue(set(text) & DIGITS)

    def test_symbols_appear_when_on(self):
        'Ek karakterler acikken 500 uzunlukta bir sifrede en az bir string.punctuation sembolu gorunur.'
        text = generate_password(500, True)
        self.assertEqual(len(text), 500)
        self.assertTrue(set(text) & SYMBOLS)

    def test_only_letters_digits_punctuation(self):
        'Ek karakterler acikken her karakter ASCII harf, rakam veya string.punctuation semboludur.'
        allowed = LETTERS | DIGITS | SYMBOLS
        text = generate_password(500, True)
        self.assertTrue(set(text) <= allowed)

    def test_letters_present_when_on(self):
        'Ek karakterler acikken 500 uzunlukta bir sifrede en az bir ASCII harf bulunur.'
        text = generate_password(500, True)
        self.assertTrue(set(text) & LETTERS)

    def test_repeated_calls_differ(self):
        'Uzunluk 30 ve ek karakterler acik iki cagri her biri 30 karakter verir ve sonuclar birbirinden farklidir.'
        first = generate_password(30, True)
        second = generate_password(30, True)
        self.assertEqual(len(first), 30)
        self.assertEqual(len(second), 30)
        self.assertNotEqual(first, second)


class TextMakerProgramTest(unittest.TestCase):
    def test_program_shows_text_without_extras(self):
        'Uzunluk 12, sonra hayir yazilinca Sifre: ile baslayan satir gosterilir ve cikis kodu 0 olur.'
        run_program(self, 'text_maker_cli.py', stdin='12\nhayir\n', shows=['Sifre:'], exit_code=0)

    def test_program_shows_text_with_extras(self):
        'Uzunluk 20, sonra evet yazilinca Sifre: ile baslayan satir gosterilir ve cikis kodu 0 olur.'
        run_program(self, 'text_maker_cli.py', stdin='20\nevet\n', shows=['Sifre:'], exit_code=0)

    def test_program_zero_length_message(self):
        'Uzunluk 0 yazilinca Uzunluk 1 veya daha buyuk bir tam sayi olmali mesaji gosterilir, Sifre: gosterilmez ve cikis kodu 2 olur.'
        run_program(self, 'text_maker_cli.py', stdin='0\nhayir\n', shows=['Uzunluk 1 veya daha buyuk bir tam sayi olmali'], hides=['Sifre:'], exit_code=2)

    def test_program_negative_length_message(self):
        'Uzunluk -3 yazilinca Uzunluk 1 veya daha buyuk bir tam sayi olmali mesaji gosterilir, Sifre: gosterilmez ve cikis kodu 2 olur.'
        run_program(self, 'text_maker_cli.py', stdin='-3\nevet\n', shows=['Uzunluk 1 veya daha buyuk bir tam sayi olmali'], hides=['Sifre:'], exit_code=2)

    def test_program_text_length_message(self):
        'Uzunluk olarak abc yazilinca Uzunluk 1 veya daha buyuk bir tam sayi olmali mesaji gosterilir, Sifre: gosterilmez ve cikis kodu 2 olur.'
        run_program(self, 'text_maker_cli.py', stdin='abc\n', shows=['Uzunluk 1 veya daha buyuk bir tam sayi olmali'], hides=['Sifre:'], exit_code=2)
