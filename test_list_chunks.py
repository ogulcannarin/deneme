import unittest

from list_chunks import chunks, windows


class ChunksTests(unittest.TestCase):
    def test_chunks_sirali_bolme_son_parca_kisa(self):
        """chunks([1,2,3,4,5], 2) sirayla [[1,2],[3,4],[5]] dondurmeli; son parca kisa olabilir."""
        self.assertEqual(chunks([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])

    def test_chunks_tam_bolunen_uzunluk(self):
        """chunks([1,2,3,4], 2) tam bolunurse [[1,2],[3,4]] dondurmeli."""
        self.assertEqual(chunks([1, 2, 3, 4], 2), [[1, 2], [3, 4]])

    def test_chunks_bos_liste(self):
        """chunks([], 3) bos liste [] dondurmeli."""
        self.assertEqual(chunks([], 3), [])

    def test_chunks_size_1_kabul(self):
        """chunks([1,2,3], 1) size=1 siniri icin [[1],[2],[3]] dondurmeli."""
        self.assertEqual(chunks([1, 2, 3], 1), [[1], [2], [3]])

    def test_chunks_size_listeden_buyuk(self):
        """chunks([1,2], 5) tek parca [[1,2]] dondurmeli."""
        self.assertEqual(chunks([1, 2], 5), [[1, 2]])

    def test_chunks_size_0_hata(self):
        """chunks size=0 icin ValueError firlatmali."""
        with self.assertRaises(ValueError):
            chunks([1, 2, 3], 0)

    def test_chunks_size_negatif_hata(self):
        """chunks size=-1 icin ValueError firlatmali."""
        with self.assertRaises(ValueError):
            chunks([1, 2, 3], -1)

    def test_chunks_girdi_degismez(self):
        """chunks girdi listesini degistirmemeli; sonuc dogru olmali ve girdi [1..5] kalmali."""
        items = [1, 2, 3, 4, 5]
        result = chunks(items, 2)
        self.assertEqual(result, [[1, 2], [3, 4], [5]])
        self.assertEqual(items, [1, 2, 3, 4, 5])


class WindowsTests(unittest.TestCase):
    def test_windows_kayan_pencere(self):
        """windows([1,2,3,4], 2) sirayla [[1,2],[2,3],[3,4]] dondurmeli."""
        self.assertEqual(windows([1, 2, 3, 4], 2), [[1, 2], [2, 3], [3, 4]])

    def test_windows_liste_size_esit(self):
        """windows([1,2,3], 3) tek pencere [[1,2,3]] dondurmeli."""
        self.assertEqual(windows([1, 2, 3], 3), [[1, 2, 3]])

    def test_windows_liste_size_den_kisa_bos(self):
        """windows([1,2], 3) liste size'dan kisa oldugu icin [] dondurmeli."""
        self.assertEqual(windows([1, 2], 3), [])

    def test_windows_bos_liste(self):
        """windows([], 2) bos liste [] dondurmeli."""
        self.assertEqual(windows([], 2), [])

    def test_windows_size_1_kabul(self):
        """windows([1,2,3], 1) size=1 siniri icin [[1],[2],[3]] dondurmeli."""
        self.assertEqual(windows([1, 2, 3], 1), [[1], [2], [3]])

    def test_windows_size_0_hata(self):
        """windows size=0 icin ValueError firlatmali."""
        with self.assertRaises(ValueError):
            windows([1, 2, 3], 0)

    def test_windows_size_negatif_hata(self):
        """windows size=-1 icin ValueError firlatmali."""
        with self.assertRaises(ValueError):
            windows([1, 2, 3], -1)

    def test_windows_girdi_degismez(self):
        """windows girdi listesini degistirmemeli; sonuc dogru olmali ve girdi [1..4] kalmali."""
        items = [1, 2, 3, 4]
        result = windows(items, 2)
        self.assertEqual(result, [[1, 2], [2, 3], [3, 4]])
        self.assertEqual(items, [1, 2, 3, 4])


if __name__ == '__main__':
    unittest.main()
