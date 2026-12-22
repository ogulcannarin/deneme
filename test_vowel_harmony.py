import unittest
from vowel_harmony import follows_harmony


class VowelHarmonyTests(unittest.TestCase):
    def test_module_exposes_follows_harmony(self):
        """follows_harmony(word) is importable from vowel_harmony and returns True for 'bal' (back vowel only) and False for 'kitap' (mixed)."""
        self.assertIs(follows_harmony('bal'), True)
        self.assertIs(follows_harmony('kitap'), False)

    def test_back_vowels_only_is_true(self):
        """A word whose vowels are all back vowels (a, i, o, u with the dotless i ı) gives True: 'kapı' (a, ı) and 'okul' (o, u)."""
        self.assertIs(follows_harmony('kapı'), True)
        self.assertIs(follows_harmony('okul'), True)

    def test_back_vowels_repeated_is_true(self):
        """A word where every vowel is one back vowel repeated gives True: 'masa' (a, a) and 'uu' (u, u)."""
        self.assertIs(follows_harmony('masa'), True)
        self.assertIs(follows_harmony('uu'), True)

    def test_each_back_vowel_alone_is_true(self):
        """Each of the back vowels a, ı, o, u used alone as a word's vowel set gives True: 'bal', 'kıs', 'top', 'tur'."""
        for word in ['bal', 'kıs', 'top', 'tur']:
            with self.subTest(word=word):
                self.assertIs(follows_harmony(word), True)

    def test_front_vowels_only_is_true(self):
        """A word whose vowels are all front vowels (e, i, ö, ü) gives True: 'evler' (e, e) and 'gül' (ü)."""
        self.assertIs(follows_harmony('evler'), True)
        self.assertIs(follows_harmony('gül'), True)

    def test_front_vowels_repeated_is_true(self):
        """A word where every vowel is one front vowel repeated gives True: 'iki' (i, i) and 'göz' with ö only: 'öö'."""
        self.assertIs(follows_harmony('iki'), True)
        self.assertIs(follows_harmony('öö'), True)

    def test_each_front_vowel_alone_is_true(self):
        """Each of the front vowels e, i, ö, ü used alone as a word's vowel set gives True: 'el', 'iç', 'söz', 'gül'."""
        for word in ['el', 'iç', 'söz', 'gül']:
            with self.subTest(word=word):
                self.assertIs(follows_harmony(word), True)

    def test_back_and_front_mixed_is_false(self):
        """A word containing both back and front vowels gives False: 'kitap' (i, a) and 'elma' (e, a)."""
        self.assertIs(follows_harmony('kitap'), False)
        self.assertIs(follows_harmony('elma'), False)

    def test_mixed_with_only_last_vowel_different_is_false(self):
        """A word whose last vowel differs in backness from the others gives False: 'kalem' (a, e)."""
        self.assertIs(follows_harmony('kalem'), False)

    def test_mixed_dotless_and_dotted_i_is_false(self):
        """A word mixing the back vowel ı with the front vowel i gives False: 'ıki' (ı, i)."""
        self.assertIs(follows_harmony('ıki'), False)

    def test_mixed_far_apart_vowels_is_false(self):
        """Back and front vowels mixed at the start and end of a long word give False: 'kalemlerinde' contains a and e."""
        self.assertIs(follows_harmony('kalemlerinde'), False)

    def test_single_vowel_word_is_true(self):
        """A word with exactly one vowel gives True, whether the vowel is back or front: 'kal' (a) and 'ev' (e)."""
        self.assertIs(follows_harmony('kal'), True)
        self.assertIs(follows_harmony('ev'), True)

    def test_word_with_only_one_vowel_letter_is_true(self):
        """A one-letter vowel word gives True: 'a' and 'ö'."""
        self.assertIs(follows_harmony('a'), True)
        self.assertIs(follows_harmony('ö'), True)

    def test_word_without_vowels_is_true(self):
        """A word with no vowels at all gives True: 'brk' and 'strç' contain only consonants."""
        self.assertIs(follows_harmony('brk'), True)
        self.assertIs(follows_harmony('strç'), True)

    def test_consonants_are_ignored(self):
        """Consonants do not affect the result: 'kardeşlerimiz' is mixed (a, e, i) so False, while 'kardaş' (a, a) is True."""
        self.assertIs(follows_harmony('kardeşlerimiz'), False)
        self.assertIs(follows_harmony('kardaş'), True)

    def test_back_and_front_difference_not_only_by_consonant(self):
        """Two back-only words with different consonants both give True: 'bağ' and 'mum' (u only)."""
        self.assertIs(follows_harmony('bağ'), True)
        self.assertIs(follows_harmony('mum'), True)


if __name__ == '__main__':
    unittest.main()
