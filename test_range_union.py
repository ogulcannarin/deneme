import unittest
from range_union import merge


class MergeTests(unittest.TestCase):
    def test_bos_girdi_bos_liste(self):
        """Boş girdi listesi için merge boş liste döndürmeli."""
        self.assertEqual(merge([]), [])

    def test_tek_aralik_degismeden_doner(self):
        """Tek bir aralık girdisi aynen tek elemanlı liste olarak dönmeli."""
        self.assertEqual(merge([(1, 5)]), [(1, 5)])

    def test_sonuc_tuple_listesi(self):
        """Sonuç, (başlangıç, bitiş) tuple'larından oluşan bir liste olmalı."""
        result = merge([(3, 4), (1, 2)])
        self.assertIsInstance(result, list)
        for item in result:
            self.assertIsInstance(item, tuple)
            self.assertEqual(len(item), 2)
        self.assertEqual(result, [(1, 2), (3, 4)])

    def test_ortusen_araliklar_birlesir(self):
        """Kesişen (1,5) ve (3,8) aralıkları tek (1,8) aralığında birleşmeli."""
        self.assertEqual(merge([(1, 5), (3, 8)]), [(1, 8)])

    def test_ic_ice_aralik_birlesir(self):
        """(2,3) aralığı (1,10) içinde ise sonuç yalnızca (1,10) olmalı."""
        self.assertEqual(merge([(1, 10), (2, 3)]), [(1, 10)])

    def test_uc_uca_araliklar_birlesir(self):
        """Bitişi başlangıcına eşit olan (1,2) ve (2,3) aralıkları (1,3) olarak birleşmeli."""
        self.assertEqual(merge([(1, 2), (2, 3)]), [(1, 3)])

    def test_uc_uca_zincir_birlesir(self):
        """Zincir (1,2),(2,4),(4,6) tek (1,6) aralığında birleşmeli."""
        self.assertEqual(merge([(1, 2), (2, 4), (4, 6)]), [(1, 6)])

    def test_ayri_araliklar_ayri_kalir(self):
        """(1,2) ve (3,4) değmediği için iki ayrı aralık olarak kalmalı."""
        self.assertEqual(merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)])

    def test_sonuc_baslangica_gore_artan(self):
        """Sonuç başlangıç değerine göre artan sırada olmalı."""
        result = merge([(5, 6), (1, 2), (3, 4)])
        self.assertEqual(result, [(1, 2), (3, 4), (5, 6)])
        starts = [item[0] for item in result]
        self.assertEqual(starts, sorted(starts))

    def test_rastgele_sira_dogru_sonuc(self):
        """Karışık sıradaki girdi, sıralı girdiyle aynı birleşik sonucu vermeli."""
        shuffled = [(8, 9), (1, 3), (7, 8), (2, 4), (10, 10)]
        self.assertEqual(merge(shuffled), [(1, 4), (7, 9), (10, 10)])

    def test_derece_aralik_gecerli(self):
        """Başlangıcı bitişine eşit (4,4) aralığı geçerli ve hata vermeden (4,4) dönmeli."""
        self.assertEqual(merge([(4, 4)]), [(4, 4)])

    def test_derece_aralik_birlesir(self):
        """Derece aralık (2,2), (1,2) ile birleşmeli ve sonuç (1,2) olmalı."""
        self.assertEqual(merge([(1, 2), (2, 2)]), [(1, 2)])

    def test_baslangic_bitisten_buyukse_valueerror(self):
        """Başlangıcı bitişinden büyük (5,3) aralığı ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            merge([(5, 3)])

    def test_gecersiz_aralik_herhangi_yerde_hata(self):
        """Geçersiz (5,3) aralığı listenin sonunda olsa bile ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            merge([(1, 2), (4, 6), (5, 3)])

    def test_bitis_baslangictan_kucuk_ilk_sirada_hata(self):
        """Geçersiz (9,1) aralığı listenin başında olsa da ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            merge([(9, 1), (2, 3)])


if __name__ == '__main__':
    unittest.main()
