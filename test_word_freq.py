import unittest
from word_freq import top_words


class TopWordsTest(unittest.TestCase):
    def test_returns_top_n_pairs_in_order(self):
        """top_words(text, n) returns the n most frequent words as (word, count) tuples, most frequent first."""
        result = top_words("a b a c b a", 2)
        self.assertEqual(result, [("a", 3), ("b", 2)])

    def test_non_letters_are_separators(self):
        """Any character with isalpha() false (digits, punctuation, spaces) separates words; 'ab1cd, ab-cd' gives ab:2 and cd:2."""
        result = top_words("ab1cd, ab-cd", 5)
        self.assertEqual(result, [("ab", 2), ("cd", 2)])

    def test_non_ascii_letters_form_words(self):
        """Non-ASCII letters count as word characters: 'çay ÇAY' gives ('çay', 2)."""
        result = top_words("çay ÇAY", 1)
        self.assertEqual(result, [("çay", 2)])

    def test_case_insensitive_counting(self):
        """Occurrences differing only by case are counted together: 'Elma elma ELMA' gives ('elma', 3)."""
        result = top_words("Elma elma ELMA", 1)
        self.assertEqual(result, [("elma", 3)])

    def test_words_returned_lowercase(self):
        """Returned words are lower case: 'Merhaba' is returned as 'merhaba'."""
        result = top_words("Merhaba", 1)
        self.assertEqual(result, [("merhaba", 1)])

    def test_sorted_by_count_then_alphabetically(self):
        """Higher counts come first even when alphabetically later: 'zeta zeta alfa' gives [('zeta', 2), ('alfa', 1)]."""
        result = top_words("zeta zeta alfa", 2)
        self.assertEqual(result, [("zeta", 2), ("alfa", 1)])

    def test_equal_counts_sorted_alphabetically(self):
        """Words with equal counts are sorted ascending by string comparison: 'b a c' with n=3 gives a, b, c."""
        result = top_words("b a c", 3)
        self.assertEqual(result, [("a", 1), ("b", 1), ("c", 1)])

    def test_n_equal_one_is_accepted(self):
        """n = 1 is accepted and returns exactly one most frequent pair: 'x y x' gives [('x', 2)]."""
        result = top_words("x y x", 1)
        self.assertEqual(result, [("x", 2)])

    def test_n_below_one_raises_value_error(self):
        """n = 0 and n = -1 each raise ValueError."""
        with self.assertRaises(ValueError):
            top_words("a b", 0)
        with self.assertRaises(ValueError):
            top_words("a b", -1)

    def test_fewer_words_than_n_returns_all(self):
        """When the text has fewer distinct words than n, all of them are returned: 'a b' with n=10 gives 2 pairs."""
        result = top_words("a b", 10)
        self.assertEqual(result, [("a", 1), ("b", 1)])

    def test_n_equal_distinct_count_returns_all(self):
        """When n equals the number of distinct words, all of them are returned: 'a a b' with n=2 gives [('a', 2), ('b', 1)]."""
        result = top_words("a a b", 2)
        self.assertEqual(result, [("a", 2), ("b", 1)])

    def test_text_without_words_returns_empty_list(self):
        """Empty text and text with no letters ('123 !?') both return an empty list."""
        self.assertEqual(top_words("", 3), [])
        self.assertEqual(top_words("123 !?", 3), [])

    def test_turkish_capital_dotted_i_split_then_lowered(self):
        """Words are split on the original text first, then each word is lower-cased: 'İstanbul' becomes 'i' + U+0307 + 'stanbul'."""
        result = top_words("\u0130stanbul", 1)
        self.assertEqual(result, [("i\u0307stanbul", 1)])


if __name__ == "__main__":
    unittest.main()
