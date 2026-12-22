import unittest
from word_freq import top_words


class TopWordsTest(unittest.TestCase):
    def test_counts_and_returns_top_n(self):
        """top_words metni sayar ve en sik n kelimeyi (kelime, sayi) ciftleri olarak dondurur."""
        result = top_words("a b a c b a", 2)
        self.assertEqual(result, [("a", 3), ("b", 2)])

    def test_truncates_to_n_most_frequent(self):
        """Kelime sayisi n'den fazlaysa yalnizca en sik n kelime dondurulur."""
        result = top_words("x x x y y z w", 1)
        self.assertEqual(result, [("x", 3)])

    def test_returns_list_of_tuples_with_int_counts(self):
        """Donus degeri her biri (str, int) olan tuple'lardan olusan bir listedir."""
        result = top_words("merhaba merhaba", 1)
        self.assertIsInstance(result, list)
        self.assertIsInstance(result[0], tuple)
        self.assertIsInstance(result[0][0], str)
        self.assertIsInstance(result[0][1], int)
        self.assertEqual(result[0][1], 2)

    def test_word_is_maximal_run_of_letters(self):
        """Kelime yalnizca harflerden olusan en uzun dizidir; rakam, bosluk ve noktalama ayiracdir."""
        result = top_words("abc123abc\nhello,world!hello\tabc", 3)
        self.assertEqual(result, [("abc", 3), ("hello", 2), ("world", 1)])

    def test_non_ascii_letters_form_words(self):
        """str.isalpha() dogru olan Unicode harfler kelime parcasidir: 'Çiğ köfte, çiğ' -> çiğ 2, köfte 1."""
        result = top_words("Çiğ köfte, çiğ", 2)
        self.assertEqual(result, [("çiğ", 2), ("köfte", 1)])

    def test_comparison_is_case_insensitive_and_lowercase(self):
        """Karsilastirma kucuk harfe cevrilerek yapilir ve donen kelimeler kucuk harflidir."""
        result = top_words("Apple APPLE apple Banana", 2)
        self.assertEqual(result, [("apple", 3), ("banana", 1)])

    def test_sorted_by_count_descending(self):
        """Sonuc once sayiya gore azalan sirali olur; alfabetik sira sayidan once gelmez."""
        result = top_words("zebra zebra apple", 2)
        self.assertEqual(result, [("zebra", 2), ("apple", 1)])

    def test_equal_counts_sorted_alphabetically(self):
        """Esit sayida olan kelimeler alfabetik artan sirada dondurulur: pear, apple, fig -> apple, fig, pear."""
        result = top_words("pear apple fig", 3)
        self.assertEqual(result, [("apple", 1), ("fig", 1), ("pear", 1)])

    def test_n_one_is_accepted(self):
        """n = 1 gecerli bir degerdir ve en sik tek kelimeyi dondurur."""
        result = top_words("x y x", 1)
        self.assertEqual(result, [("x", 2)])

    def test_n_zero_raises_value_error(self):
        """n = 0 oldugunda ValueError firlatilir."""
        with self.assertRaises(ValueError):
            top_words("a b", 0)

    def test_n_negative_raises_value_error(self):
        """n = -1 oldugunda ValueError firlatilir."""
        with self.assertRaises(ValueError):
            top_words("a b", -1)

    def test_fewer_distinct_words_than_n_returns_all(self):
        """Farkli kelime sayisi n'den azsa hepsi dondurulur."""
        result = top_words("b a", 10)
        self.assertEqual(result, [("a", 1), ("b", 1)])

    def test_exactly_n_distinct_words_returns_all(self):
        """Farkli kelime sayisi tam olarak n ise hepsi dondurulur."""
        result = top_words("b a", 2)
        self.assertEqual(result, [("a", 1), ("b", 1)])

    def test_text_without_words_returns_empty_list(self):
        """Kelime iceremeyen metin icin bos liste dondurulur."""
        self.assertEqual(top_words("", 3), [])
        self.assertEqual(top_words("123 !? 456", 3), [])


if __name__ == "__main__":
    unittest.main()
