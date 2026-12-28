import unittest
from heceleme import syllabify, hyphenate

VOWELS = 'aeıioöuüAEIİOÖUÜ'


class SyllabifyTests(unittest.TestCase):
    def test_r1_joined_syllables_give_word(self):
        """Hecelerin birleşimi kelimenin aynısını vermeli (r1)."""
        for w in ['kelime', 'transfer', 'Türkçe', 'ankara', 'ideal', 'ağaç']:
            self.assertEqual(''.join(syllabify(w)), w)

    def test_r1_syllables_in_order(self):
        """'kelime' kelimesi ['ke', 'li', 'me'] olarak sırayla dönmeli (r1)."""
        self.assertEqual(syllabify('kelime'), ['ke', 'li', 'me'])

    def test_r1_single_syllable_word(self):
        """Tek heceli 'at' kelimesi ['at'] olarak dönmeli (r1)."""
        self.assertEqual(syllabify('at'), ['at'])

    def test_r2_each_syllable_has_one_vowel(self):
        """Her hecede tam olarak bir sesli harf bulunmalı (r2)."""
        for w in ['kelime', 'transfer', 'Türkçe', 'ankara', 'ideal']:
            for s in syllabify(w):
                count = sum(1 for c in s if c in VOWELS)
                self.assertEqual(count, 1)

    def test_r2_single_consonant_goes_to_next_syllable(self):
        """İki sesli arasındaki tek ünsüz sonraki heceye geçmeli: 'ağaç' -> ['a', 'ğaç'] (r2)."""
        self.assertEqual(syllabify('ağaç'), ['a', 'ğaç'])

    def test_r2_two_consonants_are_split(self):
        """İki sesli arasındaki iki ünsüz hecelere bölünmeli: 'ankara' -> ['an', 'ka', 'ra'] (r2)."""
        self.assertEqual(syllabify('ankara'), ['an', 'ka', 'ra'])

    def test_r2_adjacent_vowels_split(self):
        """Yan yana iki sesli ayrı hecelere ayrılmalı, tek ünsüz sonraki heceye geçmeli: 'ideal' -> ['i', 'de', 'al'] (r2)."""
        self.assertEqual(syllabify('ideal'), ['i', 'de', 'al'])

    def test_q2_three_consonants_split_before_last(self):
        """Üç ünsüz kümesi son ünsüzden önce bölünmeli: 'transfer' -> ['trans', 'fer'] (q2)."""
        self.assertEqual(syllabify('transfer'), ['trans', 'fer'])

    def test_q5_keeps_letter_case(self):
        """Büyük harfler korunmalı: 'Ankara' -> ['An', 'ka', 'ra'] (q5)."""
        self.assertEqual(syllabify('Ankara'), ['An', 'ka', 'ra'])

    def test_q3_empty_word_raises_value_error(self):
        """Boş metin ValueError fırlatmalı (q3)."""
        with self.assertRaises(ValueError):
            syllabify('')

    def test_q3_word_without_vowel_raises_value_error(self):
        """Sesli harfi olmayan metin ValueError fırlatmalı (q3)."""
        with self.assertRaises(ValueError):
            syllabify('brk')

    def test_q3_non_letter_raises_value_error(self):
        """Harf olmayan karakter içeren metin ValueError fırlatmalı (q3)."""
        for bad in ['ev1', 'ev evi', 'kitap!', 'ev-ev']:
            with self.assertRaises(ValueError):
                syllabify(bad)

    def test_q7_returns_list_of_strings(self):
        """Sonuç metin hecelerinden oluşan bir liste olmalı: 'kitap' -> ['ki', 'tap'] (q7)."""
        self.assertEqual(syllabify('kitap'), ['ki', 'tap'])


class HyphenateTests(unittest.TestCase):
    def test_r3_fitting_word_returns_word_and_empty_rest(self):
        """Kelime genişliğe sığınca (kelime, '') dönmeli (r3)."""
        self.assertEqual(hyphenate('kelime', 10), ('kelime', ''))

    def test_q6_word_equal_to_width_is_not_split(self):
        """Kelime tam genişlikteyse bölünmemeli: genişlik 6, 'kelime' -> ('kelime', '') (q6)."""
        self.assertEqual(hyphenate('kelime', 6), ('kelime', ''))

    def test_q6_word_wider_than_width_is_split(self):
        """Kelime genişlikten geniş olunca bölünmeli: genişlik 5, 'kelime' -> ('keli-', 'me') (q6)."""
        self.assertEqual(hyphenate('kelime', 5), ('keli-', 'me'))

    def test_q1_hyphen_counts_toward_width(self):
        """Tire genişliğe dahil: genişlik 4 için 'kelime' -> ('ke-', 'lime') (q1)."""
        self.assertEqual(hyphenate('kelime', 4), ('ke-', 'lime'))

    def test_q1_first_part_plus_hyphen_at_width_three(self):
        """Genişlik 3 için 'kelime' -> ('ke-', 'lime'); ilk parça tireyle 3 karakter olmalı (q1)."""
        self.assertEqual(hyphenate('kelime', 3), ('ke-', 'lime'))

    def test_r4_longest_fitting_first_part_is_chosen(self):
        """Sığan en uzun hece sınırı seçilmeli: genişlik 5 için 'kelime' -> ('keli-', 'me') (r4)."""
        self.assertEqual(hyphenate('kelime', 5), ('keli-', 'me'))

    def test_r4_split_only_at_syllable_boundary(self):
        """Bölme yalnızca hece sınırında olmalı: genişlik 5 için 'transfer' -> ('', 'transfer') (r4, q4)."""
        self.assertEqual(hyphenate('transfer', 5), ('', 'transfer'))

    def test_r4_rest_and_first_part_rebuild_word(self):
        """İlk parça tiresiz ve kalan birleşince kelime oluşmalı (r4)."""
        for w, width in [('kelime', 3), ('kelime', 5), ('transfer', 6), ('Ankara', 4)]:
            first, rest = hyphenate(w, width)
            self.assertEqual(first[:-1] + rest, w)

    def test_q4_no_boundary_fits_returns_empty_first(self):
        """Hiçbir hece sınırı sığmazsa ('', kelime) dönmeli: genişlik 2, 'kelime' (q4)."""
        self.assertEqual(hyphenate('kelime', 2), ('', 'kelime'))

    def test_r5_hyphen_only_at_end_of_first_part(self):
        """Tire yalnızca ilk parçanın sonunda olmalı; kalan kısımda tire olmamalı (r5)."""
        first, rest = hyphenate('transfer', 6)
        self.assertEqual(first, 'trans-')
        self.assertEqual(first.count('-'), 1)
        self.assertNotIn('-', rest)

    def test_q2_hyphenate_three_consonants_split_before_last(self):
        """Üç ünsüzde bölme son ünsüzden önce olmalı: genişlik 6, 'transfer' -> ('trans-', 'fer') (q2)."""
        self.assertEqual(hyphenate('transfer', 6), ('trans-', 'fer'))

    def test_q5_hyphenate_keeps_case(self):
        """Bölmede harf büyüklüğü korunmalı: 'Ankara' genişlik 3 -> ('An-', 'kara') (q5)."""
        self.assertEqual(hyphenate('Ankara', 3), ('An-', 'kara'))

    def test_q4_hyphenate_case_no_fit(self):
        """Sığmayan büyük harfli kelime ('', kelime) dönmeli: 'Ankara' genişlik 2 (q4, q5)."""
        self.assertEqual(hyphenate('Ankara', 2), ('', 'Ankara'))


class ModuleTests(unittest.TestCase):
    def test_r6_module_functions_work(self):
        """heceleme modülü syllabify ve hyphenate fonksiyonlarını içermeli ve çalışmalı (r6)."""
        self.assertEqual(syllabify('at'), ['at'])
        self.assertEqual(hyphenate('kelime', 4), ('ke-', 'lime'))


if __name__ == '__main__':
    unittest.main()
