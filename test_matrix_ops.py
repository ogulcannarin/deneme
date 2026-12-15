import unittest
from matrix_ops import transpose, multiply


class TransposeTests(unittest.TestCase):
    def test_transpose_dikdortgen(self):
        """2x3 matris için devrik 3x2 olmalı ve result[j][i] == m[i][j] olmalı."""
        self.assertEqual(transpose([[1, 2, 3], [4, 5, 6]]), [[1, 4], [2, 5], [3, 6]])

    def test_transpose_kare_ve_tek_satir(self):
        """Kare matrisin devriği doğru olmalı; tek satırlı matris bir sütun olmalı."""
        self.assertEqual(transpose([[1, 2], [3, 4]]), [[1, 3], [2, 4]])
        self.assertEqual(transpose([[7]]), [[7]])
        self.assertEqual(transpose([[1, 2, 3]]), [[1], [2], [3]])

    def test_transpose_bos_matris_hata(self):
        """Boş matris [] için transpose ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            transpose([])

    def test_transpose_bos_satir_hata(self):
        """Boş satır içeren matris için transpose ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            transpose([[]])
        with self.assertRaises(ValueError):
            transpose([[1], []])

    def test_transpose_duzensiz_hata(self):
        """Satır uzunlukları farklı (düzensiz) matris için transpose ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            transpose([[1, 2], [3]])

    def test_transpose_girdi_degismez(self):
        """transpose girdi matrisini değiştirmemeli ve doğru devriği döndürmeli."""
        m = [[1, 2, 3], [4, 5, 6]]
        original = [row[:] for row in m]
        result = transpose(m)
        self.assertEqual(m, original)
        self.assertEqual(result, [[1, 4], [2, 5], [3, 6]])


class MultiplyTests(unittest.TestCase):
    def test_multiply_carpim(self):
        """İki 2x2 matrisin çarpımı doğru sonucu vermeli."""
        self.assertEqual(multiply([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]])

    def test_multiply_dikdortgen_sonuc(self):
        """2x3 ile 3x1 çarpımı 2x1 boyutunda doğru sonucu vermeli."""
        self.assertEqual(multiply([[1, 2, 3], [4, 5, 6]], [[1], [2], [3]]), [[14], [32]])

    def test_multiply_uyumsuz_boyut_hata(self):
        """a'nın sütun sayısı b'nin satır sayısına eşit değilse multiply ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            multiply([[1, 2, 3], [4, 5, 6]], [[1, 2], [3, 4]])
        with self.assertRaises(ValueError):
            multiply([[1, 2]], [[1, 2], [3, 4], [5, 6]])

    def test_multiply_sinir_uyumlu(self):
        """Sütun sayısı tam olarak satır sayısına eşitken (1 ve 1) çarpım kabul edilmeli."""
        self.assertEqual(multiply([[2]], [[3, 4]]), [[6, 8]])

    def test_multiply_bos_matris_hata(self):
        """Her iki konumda da boş matris [] için multiply ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            multiply([], [[1]])
        with self.assertRaises(ValueError):
            multiply([[1]], [])

    def test_multiply_bos_satir_hata(self):
        """Boş satır içeren matris için multiply ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            multiply([[]], [[1]])
        with self.assertRaises(ValueError):
            multiply([[1]], [[], []])

    def test_multiply_duzensiz_hata(self):
        """Satır uzunlukları farklı (düzensiz) matris için multiply ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            multiply([[1, 2], [3]], [[1], [2]])
        with self.assertRaises(ValueError):
            multiply([[1]], [[1, 2], [3]])

    def test_multiply_girdi_degismez(self):
        """multiply girdi matrislerini değiştirmemeli ve doğru çarpımı döndürmeli."""
        a = [[1, 2], [3, 4]]
        b = [[5, 6], [7, 8]]
        a_original = [row[:] for row in a]
        b_original = [row[:] for row in b]
        result = multiply(a, b)
        self.assertEqual(a, a_original)
        self.assertEqual(b, b_original)
        self.assertEqual(result, [[19, 22], [43, 50]])


if __name__ == '__main__':
    unittest.main()
