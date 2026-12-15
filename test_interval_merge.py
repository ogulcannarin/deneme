import unittest

from interval_merge import merge


class MergeTests(unittest.TestCase):
    def test_returns_list_of_tuples(self):
        """merge bir liste döndürür ve her eleman (başlangıç, bitiş) çifti olan bir tuple'dır."""
        result = merge([(1, 2), (5, 6)])
        self.assertIsInstance(result, list)
        for item in result:
            self.assertIsInstance(item, tuple)
            self.assertEqual(len(item), 2)

    def test_single_interval_unchanged(self):
        """Tek bir aralık girdisi aynen (başlangıç, bitiş) olarak tek elemanlı listede döner."""
        self.assertEqual(merge([(3, 7)]), [(3, 7)])

    def test_overlapping_intervals_merge(self):
        """Çakışan aralıklar (1,5) ve (3,8) tek bir (1,8) aralığında birleşir."""
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_contained_interval_absorbed(self):
        """Bir aralığın tamamen içinde kalan (2,3), (1,10) ile birleşip (1,10) sonucunu verir."""
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_touching_intervals_merge(self):
        """Uç uca değen (1,2) ve (2,4) aralıkları tek bir (1,4) aralığında birleşir."""
        self.assertEqual(merge([(1, 2), (2, 4)]), [(1, 4)])

    def test_chain_of_touching_intervals_merges_all(self):
        """Zincirleme uç uca değen (1,2), (2,3), (3,4) aralıkları tek (1,4) aralığına dönüşür."""
        self.assertEqual(merge([(1, 2), (2, 3), (3, 4)]), [(1, 4)])

    def test_separated_intervals_stay_apart(self):
        """Değmeyen (1,2) ve (3,4) aralıkları birleşmez, sonuçta ayrı iki aralık olarak kalır."""
        self.assertEqual(merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)])

    def test_result_sorted_by_start(self):
        """Sonuç aralıkları başlangıç değerine göre artan sırada döner."""
        self.assertEqual(
            merge([(10, 12), (1, 2), (5, 6)]),
            [(1, 2), (5, 6), (10, 12)],
        )

    def test_input_order_does_not_change_result(self):
        """Aynı aralıklar farklı girdi sıralarıyla verildiğinde sonuç aynı çıkar."""
        first = merge([(1, 3), (2, 6), (8, 10), (15, 18)])
        second = merge([(15, 18), (8, 10), (2, 6), (1, 3)])
        self.assertEqual(first, [(1, 6), (8, 10), (15, 18)])
        self.assertEqual(second, first)

    def test_empty_input_returns_empty_list(self):
        """Boş girdi listesi için merge boş liste döndürür."""
        self.assertEqual(merge([]), [])

    def test_start_greater_than_end_raises_value_error(self):
        """Başlangıcı bitişinden büyük bir aralık (5, 2) ValueError fırlatır."""
        with self.assertRaises(ValueError):
            merge([(1, 2), (5, 2)])

    def test_single_point_interval_accepted(self):
        """Başlangıcı bitişine eşit olan (4, 4) aralığı geçerlidir ve ValueError fırlatmaz, (4, 4) olarak döner."""
        self.assertEqual(merge([(4, 4)]), [(4, 4)])
