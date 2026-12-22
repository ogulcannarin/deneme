import unittest
from range_union import merge, total_length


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

    def test_merge_girdiyi_degistirmez(self):
        """merge [(5,6),(1,2),(3,4)] için [(1,2),(3,4),(5,6)] döndürmeli ve girdi listesi aynı sırada kalmalı."""
        a = [(5, 6), (1, 2), (3, 4)]
        result = merge(a)
        self.assertEqual(result, [(1, 2), (3, 4), (5, 6)])
        self.assertEqual(a, [(5, 6), (1, 2), (3, 4)])

    def test_merge_girdi_icerigi_ve_sirasi_korunur(self):
        """Örtüşen girdi [(3,8),(1,5),(3,4),(10,10)] için merge [(1,8),(10,10)] döndürmeli ve girdi aynen kalmalı."""
        a = [(3, 8), (1, 5), (3, 4), (10, 10)]
        before = list(a)
        result = merge(a)
        self.assertEqual(result, [(1, 8), (10, 10)])
        self.assertEqual(a, before)

    def test_merge_tekrar_cagri_ayni_sonuc(self):
        """Aynı liste ile merge iki kez çağrılınca iki sonuç da eşit olmalı."""
        a = [(5, 6), (1, 2), (3, 4)]
        first = merge(a)
        second = merge(a)
        self.assertEqual(first, second)
        self.assertEqual(first, [(1, 2), (3, 4), (5, 6)])

    def test_gecersiz_girdide_merge_listeyi_degistirmez(self):
        """Geçersiz aralık içeren girdide merge ValueError fırlatmalı ve liste değişmemeli."""
        a = [(1, 2), (9, 1), (5, 6)]
        with self.assertRaises(ValueError):
            merge(a)
        self.assertEqual(a, [(1, 2), (9, 1), (5, 6)])


class TotalLengthTests(unittest.TestCase):
    def test_toplam_bos_girdi_sifir(self):
        """Boş girdi listesi için total_length 0 döndürmeli."""
        self.assertEqual(total_length([]), 0)

    def test_toplam_tek_aralik_uzunlugu(self):
        """Tek (1,5) aralığı için total_length bitiş minus başlangıç olan 4 döndürmeli."""
        self.assertEqual(total_length([(1, 5)]), 4)

    def test_toplam_derece_aralik_sifir(self):
        """Başlangıcı bitişine eşit (4,4) aralığının uzunluğu 0 olmalı."""
        self.assertEqual(total_length([(4, 4)]), 0)

    def test_toplam_ortusen_bir_kez_sayilir(self):
        """Kesişen (1,5) ve (3,8) birleşip (1,8) olmalı; total_length 7 döndürmeli."""
        self.assertEqual(total_length([(1, 5), (3, 8)]), 7)

    def test_toplam_uc_uca_bir_kez_sayilir(self):
        """Uç uca (1,2) ve (2,3) birleşip (1,3) olmalı; total_length 2 döndürmeli."""
        self.assertEqual(total_length([(1, 2), (2, 3)]), 2)

    def test_toplam_ayri_araliklar_toplanir(self):
        """Değmeyen (1,2) ve (3,4) aralıklarının uzunlukları toplanmalı; sonuç 2 olmalı."""
        self.assertEqual(total_length([(1, 2), (3, 4)]), 2)

    def test_toplam_ic_ice_aralik_tek_sayilir(self):
        """(2,3) aralığı (1,10) içindeyse yalnızca (1,10) sayılmalı; total_length 9 olmalı."""
        self.assertEqual(total_length([(1, 10), (2, 3)]), 9)

    def test_toplam_karisik_sira_birlesik_uzunluk(self):
        """Karışık girdi önce birleştirilmeli; (1,4),(7,9),(10,10) uzunlukları toplamı 5 olmalı."""
        self.assertEqual(total_length([(8, 9), (1, 3), (7, 8), (2, 4), (10, 10)]), 5)

    def test_toplam_baslangic_bitisten_buyukse_valueerror(self):
        """Başlangıcı bitişinden büyük (5,3) aralığı total_length için ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            total_length([(5, 3)])

    def test_toplam_gecersiz_aralik_sonda_valueerror(self):
        """Geçersiz (5,3) aralığı listenin sonunda olsa da total_length ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            total_length([(1, 2), (4, 6), (5, 3)])

    def test_total_length_girdiyi_degistirmez(self):
        """[(5,6),(1,2),(3,4)] için total_length 3 döndürmeli ve girdi listesi aynı sırada kalmalı."""
        a = [(5, 6), (1, 2), (3, 4)]
        result = total_length(a)
        self.assertEqual(result, 3)
        self.assertEqual(a, [(5, 6), (1, 2), (3, 4)])

    def test_total_length_karisik_girdi_sirasi_korunur(self):
        """Örtüşen karışık girdi için total_length sonrası liste aynen kalmalı ve sonuç 5 olmalı."""
        a = [(8, 9), (1, 3), (7, 8), (2, 4), (10, 10)]
        before = list(a)
        result = total_length(a)
        self.assertEqual(a, before)
        self.assertEqual(result, 5)

    def test_gecersiz_girdide_total_length_listeyi_degistirmez(self):
        """Geçersiz aralık içeren girdide total_length ValueError fırlatmalı ve liste değişmemeli."""
        a = [(1, 2), (9, 1), (5, 6)]
        with self.assertRaises(ValueError):
            total_length(a)
        self.assertEqual(a, [(1, 2), (9, 1), (5, 6)])


if __name__ == '__main__':
    unittest.main()
