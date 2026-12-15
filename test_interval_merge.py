import itertools
import unittest

from interval_merge import merge


class MergeTests(unittest.TestCase):
    def test_overlapping_intervals_merge(self):
        """Kesişen iki aralık tek aralığa birleşir: [(1,3),(2,6)] -> [(1,6)]."""
        self.assertEqual(merge([(1, 3), (2, 6)]), [(1, 6)])

    def test_touching_intervals_merge(self):
        """Bitişi diğerinin başlangıcına eşit olan aralıklar birleşir: [(1,2),(2,4)] -> [(1,4)]."""
        self.assertEqual(merge([(1, 2), (2, 4)]), [(1, 4)])

    def test_non_touching_intervals_stay_separate(self):
        """Değmeyen aralıklar ayrı kalır: [(1,2),(3,4)] -> [(1,2),(3,4)]."""
        self.assertEqual(merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)])

    def test_result_sorted_by_start(self):
        """Sonuç başlangıca göre artan sıralıdır: [(5,6),(1,2)] -> [(1,2),(5,6)]."""
        self.assertEqual(merge([(5, 6), (1, 2)]), [(1, 2), (5, 6)])

    def test_result_independent_of_input_order(self):
        """Her girdi sırası için aynı sonuç döner: (1,3),(2,4),(6,7) permütasyonları [(1,4),(6,7)] verir."""
        base = [(1, 3), (2, 4), (6, 7)]
        for perm in itertools.permutations(base):
            self.assertEqual(merge(list(perm)), [(1, 4), (6, 7)])

    def test_empty_input_gives_empty_list(self):
        """Boş girdi boş liste döndürür: merge([]) -> []."""
        self.assertEqual(merge([]), [])

    def test_start_greater_than_end_raises_value_error(self):
        """Başlangıcı bitişinden büyük bir aralık ValueError fırlatır: (5,3)."""
        with self.assertRaises(ValueError):
            merge([(5, 3)])

    def test_invalid_interval_among_valid_raises(self):
        """Geçerli aralıklar arasında bir ters aralık da ValueError fırlatır: [(1,2),(5,3)]."""
        with self.assertRaises(ValueError):
            merge([(1, 2), (5, 3)])

    def test_start_equal_to_end_is_accepted(self):
        """Başlangıcı bitişine eşit aralık geçerlidir: (3,3) -> [(3,3)]."""
        self.assertEqual(merge([(3, 3)]), [(3, 3)])

    def test_contained_interval_absorbed(self):
        """Bir aralığın içinde kalan aralık onu değiştirmez: [(1,10),(2,3)] -> [(1,10)]."""
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_single_interval_returned_unchanged(self):
        """Tek aralık aynen döner: [(1,2)] -> [(1,2)]."""
        self.assertEqual(merge([(1, 2)]), [(1, 2)])

    def test_chain_of_overlaps_merges_into_one(self):
        """Zincirleme çakışmalar tek aralığa birleşir, ayrı kalanlar korunur: [(1,4),(2,3),(3,5),(7,8)] -> [(1,5),(7,8)]."""
        self.assertEqual(merge([(1, 4), (2, 3), (3, 5), (7, 8)]), [(1, 5), (7, 8)])
