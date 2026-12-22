import unittest
from metin_say import kelimeler, en_cok
from program_runner import run_program


class KelimelerTests(unittest.TestCase):
    def test_sirali_kucuk_harf(self):
        """kelimeler returns the words in order of appearance, each lowercased, repeats kept."""
        self.assertEqual(kelimeler('Elma armut ELMA'), ['elma', 'armut', 'elma'])

    def test_kesme_isareti_kelime_icinde(self):
        """An apostrophe between two letters stays inside the word, so Ali'nin is one word."""
        self.assertEqual(kelimeler("Ali'nin kitabı"), ["ali'nin", 'kitabı'])

    def test_bas_ve_son_kesme_isareti_dahil_degil(self):
        """A leading or trailing apostrophe is not part of the word: 'merhaba' dedi' gives merhaba and dedi."""
        self.assertEqual(kelimeler("'merhaba' dedi'"), ['merhaba', 'dedi'])

    def test_ardisik_kesme_isaretleri_ayirici(self):
        """Two apostrophes in a row are separators: a''b gives a and b."""
        self.assertEqual(kelimeler("a''b"), ['a', 'b'])

    def test_rakamlar_kelimeye_dahil(self):
        """Digits belong to words: abc123 and 4x are single words."""
        self.assertEqual(kelimeler('abc123 4x'), ['abc123', '4x'])

    def test_harf_rakam_disi_ayirici(self):
        """Every character that is not a letter, digit or inner apostrophe separates words, including underscore, hyphen, comma, dot, bang and newline."""
        self.assertEqual(kelimeler('a_b,c-d.e!f\ng'), ['a', 'b', 'c', 'd', 'e', 'f', 'g'])

    def test_buyuk_i_tek_kelime(self):
        """A capital dotted I is part of its word: Istanbul written with dotted capital I is one word, lowercased with str.lower, giving i plus U+0307 and stanbul."""
        self.assertEqual(kelimeler('\u0130stanbul'), ['i\u0307stanbul'])

    def test_bos_metin(self):
        """kelimeler of an empty text returns an empty list."""
        self.assertEqual(kelimeler(''), [])


class EnCokTests(unittest.TestCase):
    def test_sirali_adet(self):
        """en_cok returns the n most frequent words as (word, count) tuples, most frequent first."""
        self.assertEqual(en_cok('b a b c a b', 2), [('b', 3), ('a', 2)])

    def test_esitlikte_alfabetik(self):
        """On equal counts the words are sorted alphabetically."""
        self.assertEqual(en_cok('c a b', 3), [('a', 1), ('b', 1), ('c', 1)])

    def test_n_bir_siniri(self):
        """n equal to 1 returns only the single most frequent word."""
        self.assertEqual(en_cok('x y x z', 1), [('x', 2)])

    def test_n_fazla_ise_hepsi(self):
        """When n is larger than the number of distinct words, every distinct word is returned."""
        self.assertEqual(en_cok('a a b', 10), [('a', 2), ('b', 1)])

    def test_haric_buyuk_kucuk_harf_onemsiz(self):
        """Words in haric are not counted, compared case-insensitively: THE in haric removes the word the."""
        self.assertEqual(en_cok('the cat the dog', 5, ('THE',)), [('cat', 1), ('dog', 1)])

    def test_haric_verilmezse_hicbiri_dislanmaz(self):
        """Without haric no word is left out: the default is an empty tuple."""
        self.assertEqual(en_cok('a a b', 2), [('a', 2), ('b', 1)])

    def test_kucuk_harfle_sayar(self):
        """Counting is case-insensitive and the returned word is lowercased: Elma, elma and ELMA count as elma 3."""
        self.assertEqual(en_cok('Elma elma ELMA', 1), [('elma', 3)])

    def test_kesme_isareti_kelime_sayilir(self):
        """Words with an inner apostrophe are counted as one word: Ali'nin twice and Ali once."""
        self.assertEqual(en_cok("Ali'nin ali'nin Ali", 2), [("ali'nin", 2), ('ali', 1)])

    def test_bos_metin_bos_liste(self):
        """en_cok of an empty text returns an empty list."""
        self.assertEqual(en_cok('', 3), [])

    def test_n_pozitif_tam_sayi_degilse_valueerror(self):
        """n that is not a positive integer (0, -1, 2.5 or the string 3) raises ValueError."""
        for bad in [0, -1, 2.5, '3']:
            with self.assertRaises(ValueError):
                en_cok('a b', bad)


class ProgramTests(unittest.TestCase):
    def test_uc_satir_ve_liste(self):
        """The program prints satir, kelime and farkli counts then each word with its count: 2 lines, 6 words, 3 distinct, elma 3, armut 2, kiraz 1."""
        run_program(self, "metin.py", args=["metin.txt"], files={"metin.txt": "elma armut elma\nkiraz elma armut\n"}, shows=["satır: 2", "kelime: 6", "farklı: 3", "elma 3", "armut 2", "kiraz 1"])

    def test_varsayilan_bes_kelime(self):
        """Without --en-cok the program lists 5 words: with a b c d e f g each once, a 1 and e 1 are shown and f 1 and g 1 are not."""
        run_program(self, "metin.py", args=["s.txt"], files={"s.txt": "a b c d e f g\n"}, shows=["kelime: 7", "farklı: 7", "a 1", "e 1"], hides=["f 1", "g 1"])

    def test_en_cok_secenegi(self):
        """--en-cok 2 lists only 2 words: with x y x z, x 2 and y 1 are shown and z 1 is not."""
        run_program(self, "metin.py", args=["s.txt", "--en-cok", "2"], files={"s.txt": "x y x z\n"}, shows=["x 2", "y 1"], hides=["z 1"])

    def test_haric_yalniz_liste_etkiler(self):
        """--haric THE,dog removes those words from the list only, case-insensitively; totals still count them: kelime 6, farkli 4, bird 1 and cat 1 shown, the 3 hidden."""
        run_program(self, "metin.py", args=["s.txt", "--en-cok", "2", "--haric", "THE,dog"], files={"s.txt": "the cat the dog the bird\n"}, shows=["kelime: 6", "farklı: 4", "bird 1", "cat 1"], hides=["the 3", "dog 1"])

    def test_bos_dosya_uc_sifir(self):
        """An empty file gives satir 0, kelime 0 and farkli 0."""
        run_program(self, "metin.py", args=["bos.txt"], files={"bos.txt": ""}, shows=["satır: 0", "kelime: 0", "farklı: 0"])

    def test_son_satir_sayilir(self):
        """A last line without a newline counts: the text a newline b has satir 2."""
        run_program(self, "metin.py", args=["s.txt"], files={"s.txt": "a\nb"}, shows=["satır: 2"])

    def test_yalniz_yeni_satir_bir_satir(self):
        """A file containing only a newline has satir 1 and kelime 0."""
        run_program(self, "metin.py", args=["s.txt"], files={"s.txt": "\n"}, shows=["satır: 1", "kelime: 0"])

    def test_kesme_isareti_programda(self):
        """In the program Ali'nin is one word: the text Ali'nin Ali'nin kitabı gives kelime 3 and ali'nin 2."""
        run_program(self, "metin.py", args=["s.txt"], files={"s.txt": "Ali'nin Ali'nin kitabı\n"}, shows=["kelime: 3", "ali'nin 2"])

    def test_turkce_utf8_dosya(self):
        """A UTF-8 file is read correctly: the text çilek çilek gives kelime 2, farklı 1 and çilek 2."""
        run_program(self, "metin.py", args=["s.txt"], files={"s.txt": "çilek çilek\n"}, shows=["kelime: 2", "farklı: 1", "çilek 2"])

    def test_dosya_yok_cikis_iki(self):
        """A missing file prints dosya bulunamadı: yok.txt, exits with code 2 and shows no traceback."""
        run_program(self, "metin.py", args=["yok.txt"], exit_code=2, shows=["dosya bulunamadı: yok.txt"], hides=["Traceback"])

    def test_n_sifir_cikis_iki(self):
        """--en-cok 0 is not a positive integer: the program exits with code 2 and shows no traceback."""
        run_program(self, "metin.py", args=["s.txt", "--en-cok", "0"], files={"s.txt": "a b\n"}, exit_code=2, hides=["Traceback"])

    def test_n_sayi_degilse_cikis_iki(self):
        """--en-cok abc is not a number: the program exits with code 2 and shows no traceback."""
        run_program(self, "metin.py", args=["s.txt", "--en-cok", "abc"], files={"s.txt": "a b\n"}, exit_code=2, hides=["Traceback"])
