import unittest
from floor_coverage import covered_area, bare_area, outline_length, deepest


class CoveredAreaTests(unittest.TestCase):
    def test_ornek_kapsama(self):
        'Örnek [(0,0,4,4),(2,2,6,6)] için covered_area 28 döndürmeli.'
        self.assertEqual(covered_area([(0, 0, 4, 4), (2, 2, 6, 6)]), 28)

    def test_bos_liste(self):
        'Boş liste için covered_area 0 döndürmeli.'
        self.assertEqual(covered_area([]), 0)

    def test_tek_parca(self):
        'Tek (1,2,4,7) parçası için covered_area 15 döndürmeli.'
        self.assertEqual(covered_area([(1, 2, 4, 7)]), 15)

    def test_ustuste_bir_kez_sayilir(self):
        'Aynı parça iki kez verildiğinde üst üste binen alan bir kez sayılmalı (16).'
        self.assertEqual(covered_area([(0, 0, 4, 4), (0, 0, 4, 4)]), 16)

    def test_ayrik_parcalar_toplanir(self):
        'Ayrık parçaların alanları toplanmalı: (0,0,1,1) ve (5,5,7,6) için 3.'
        self.assertEqual(covered_area([(0, 0, 1, 1), (5, 5, 7, 6)]), 3)

    def test_kenar_komsu_toplanir(self):
        'Ortak kenarı olan bitişik parçalar için alan 8 olmalı.'
        self.assertEqual(covered_area([(0, 0, 2, 2), (2, 0, 4, 2)]), 8)

    def test_negatif_koordinat(self):
        'Negatif koordinatlı (-3,-2,1,1) parçası için alan 12 olmalı.'
        self.assertEqual(covered_area([(-3, -2, 1, 1)]), 12)

    def test_milyar_olcek(self):
        'Milyar ölçekli iki parçanın birleşim alanı tam olarak 7*10**18 olmalı.'
        pieces = [(0, 0, 3 * 10 ** 9, 2 * 10 ** 9), (10 ** 9, 0, 4 * 10 ** 9, 10 ** 9)]
        self.assertEqual(covered_area(pieces), 7 * 10 ** 18)


class PieceValidationTests(unittest.TestCase):
    def test_gecersiz_parca_hatasi(self):
        'x1>=x2 veya y1>=y2 olan her parça için dört fonksiyon da ValueError fırlatmalı.'
        bad_pieces = [[(0, 0, 0, 5)], [(3, 0, 1, 5)], [(0, 2, 5, 2)], [(0, 5, 5, 1)]]
        for pieces in bad_pieces:
            with self.assertRaises(ValueError):
                covered_area(pieces)
            with self.assertRaises(ValueError):
                bare_area((0, 0, 6, 6), pieces)
            with self.assertRaises(ValueError):
                outline_length(pieces)
            with self.assertRaises(ValueError):
                deepest(pieces)

    def test_gecersiz_oda_hatasi(self):
        'Kuralsız oda (x1==x2 veya y1>y2) için bare_area ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            bare_area((2, 2, 2, 5), [])
        with self.assertRaises(ValueError):
            bare_area((5, 0, 1, 4), [(0, 0, 1, 1)])

    def test_60_parca_kabul(self):
        'Tam 60 parça kabul edilmeli; şerit için alan 60, çevre 122, derinlik (1,60) olmalı.'
        strip = [(i, 0, i + 1, 1) for i in range(60)]
        self.assertEqual(covered_area(strip), 60)
        self.assertEqual(outline_length(strip), 122)
        self.assertEqual(deepest(strip), (1, 60))
        self.assertEqual(bare_area((0, 0, 60, 1), strip), 0)

    def test_61_parca_hatasi(self):
        'En fazla 60 parça sınırı: 61 parça dört fonksiyonda da ValueError fırlatmalı.'
        strip = [(i, 0, i + 1, 1) for i in range(61)]
        with self.assertRaises(ValueError):
            covered_area(strip)
        with self.assertRaises(ValueError):
            bare_area((0, 0, 61, 1), strip)
        with self.assertRaises(ValueError):
            outline_length(strip)
        with self.assertRaises(ValueError):
            deepest(strip)


class BareAreaTests(unittest.TestCase):
    def test_bare_ornek(self):
        'Örnekte bare_area((0,0,6,6), iki parça) 8 döndürmeli.'
        self.assertEqual(bare_area((0, 0, 6, 6), [(0, 0, 4, 4), (2, 2, 6, 6)]), 8)

    def test_bare_parca_yok(self):
        'Parça yoksa bare_area odanın tüm alanını (36) döndürmeli.'
        self.assertEqual(bare_area((0, 0, 6, 6), []), 36)

    def test_bare_tamamen_kapali(self):
        'Oda bir parçayla tamamen kaplıysa bare_area 0 olmalı.'
        self.assertEqual(bare_area((1, 1, 3, 3), [(0, 0, 5, 5)]), 0)

    def test_bare_disa_tasma(self):
        'Odanın dışına taşan parça yalnız oda içindeki kısmıyla sayılmalı: (0,0,4,4) odası için 8.'
        self.assertEqual(bare_area((0, 0, 4, 4), [(2, -3, 10, 10)]), 8)

    def test_bare_kenar_temas(self):
        'Odaya yalnız kenardan değen parça alanı kaplamamalı: bare_area 16 olmalı.'
        self.assertEqual(bare_area((0, 0, 4, 4), [(4, 0, 8, 4)]), 16)


class OutlineLengthTests(unittest.TestCase):
    def test_outline_ornek(self):
        'Örnek [(0,0,4,4),(2,2,6,6)] için outline_length 24 olmalı.'
        self.assertEqual(outline_length([(0, 0, 4, 4), (2, 2, 6, 6)]), 24)

    def test_outline_cerceve(self):
        'Ortası boş çerçeve için dış çevre 12 + delik 4 = 16 olmalı.'
        frame = [(0, 0, 3, 1), (0, 2, 3, 3), (0, 1, 1, 2), (2, 1, 3, 2)]
        self.assertEqual(outline_length(frame), 16)

    def test_outline_tek_parca(self):
        'Tek (0,0,3,5) parçasının çevresi 16 olmalı.'
        self.assertEqual(outline_length([(0, 0, 3, 5)]), 16)

    def test_outline_ortak_kenar_haric(self):
        'Ortak kenarı olan bitişik parçalarda o kenar çevreye girmemeli: (0,0,2,2)+(2,0,4,2) için 12.'
        self.assertEqual(outline_length([(0, 0, 2, 2), (2, 0, 4, 2)]), 12)

    def test_outline_kose_temas(self):
        'Yalnız köşeden değen iki kare için çevre 8 olmalı.'
        self.assertEqual(outline_length([(0, 0, 1, 1), (1, 1, 2, 2)]), 8)

    def test_outline_bos(self):
        'Boş liste için outline_length 0 olmalı.'
        self.assertEqual(outline_length([]), 0)

    def test_outline_negatif(self):
        'Negatif koordinatlı (-2,-2,-1,-1) karesinin çevresi 4 olmalı.'
        self.assertEqual(outline_length([(-2, -2, -1, -1)]), 4)


class DeepestTests(unittest.TestCase):
    def test_deepest_ornek(self):
        'Örnek için deepest (2, 4) döndürmeli.'
        self.assertEqual(deepest([(0, 0, 4, 4), (2, 2, 6, 6)]), (2, 4))

    def test_deepest_bos(self):
        'Boş liste için deepest (0, 0) döndürmeli.'
        self.assertEqual(deepest([]), (0, 0))

    def test_deepest_tek_parca(self):
        'Tek (0,0,3,2) parçası için deepest (1, 6) döndürmeli.'
        self.assertEqual(deepest([(0, 0, 3, 2)]), (1, 6))

    def test_deepest_kenar_temas(self):
        'Yalnız kenardan değen parçalar üst üste sayılmamalı: (0,0,2,2)+(2,0,4,2) için (1, 8).'
        self.assertEqual(deepest([(0, 0, 2, 2), (2, 0, 4, 2)]), (1, 8))

    def test_deepest_kose_temas(self):
        'Yalnız köşeden değen parçalar üst üste sayılmamalı: (0,0,1,1)+(1,1,2,2) için (1, 2).'
        self.assertEqual(deepest([(0, 0, 1, 1), (1, 1, 2, 2)]), (1, 2))

    def test_deepest_uc_ust_uste(self):
        'Üç parçanın ortak bölgesi 2 birim kare... [2,4]x[2,4] alanı 4, k=3 olmalı.'
        self.assertEqual(deepest([(0, 0, 4, 4), (1, 1, 5, 5), (2, 2, 6, 6)]), (3, 4))

    def test_deepest_tam_k_alani(self):
        'Alan yalnız tam k parça üst üste olan bölge olmalı: üçüncü ayrık parça alana katılmamalı, sonuç (2, 4).'
        self.assertEqual(deepest([(0, 0, 4, 4), (2, 2, 6, 6), (10, 10, 11, 11)]), (2, 4))

    def test_deepest_negatif(self):
        'Negatif koordinatlarda iki parçanın ortak alanı 4 ve k=2 olmalı.'
        self.assertEqual(deepest([(-4, -4, 0, 0), (-2, -2, 2, 2)]), (2, 4))


if __name__ == '__main__':
    unittest.main()
