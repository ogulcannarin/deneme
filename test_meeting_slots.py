import unittest
from meeting_slots import earliest_slot


class EarliestSlotTests(unittest.TestCase):

    def test_bos_takvim_gun_basi(self):
        """Hiç dolu aralık yoksa en erken başlangıç day_start'tır (540)."""
        self.assertEqual(earliest_slot([[]], 30, 540, 1020), 540)

    def test_mesgul_sonrasi_baslar(self):
        """Kişi 540-600 meşgulse 30 dakikalık toplantı 600'de başlar."""
        self.assertEqual(earliest_slot([[(540, 600)]], 30, 540, 1020), 600)

    def test_mesgul_bitisinde_baslanabilir(self):
        """Aralık yarı açıktır: meşgul bitiş dakikası boştur, toplantı tam o dakikada başlayabilir."""
        self.assertEqual(earliest_slot([[(540, 600)]], 60, 540, 1020), 600)

    def test_mesgul_baslangicinda_bitilebilir(self):
        """Toplantı, bir sonraki meşgul aralığın başlangıç dakikasında biterse kabul edilir (540 döner)."""
        self.assertEqual(earliest_slot([[(600, 660)]], 60, 540, 1020), 540)

    def test_iki_kisi_ortak_bos_zaman(self):
        """A 540-600, B 600-650 meşgulse 30 dakikalık ortak boşluk 650'de başlar."""
        busy = [[(540, 600)], [(600, 650)]]
        self.assertEqual(earliest_slot(busy, 30, 540, 1020), 650)

    def test_sirasiz_ve_cakisan_araliklar(self):
        """Sırasız ve çakışan aralıklar birleşik meşgul süre gibi değerlendirilir; 30 dakika için sonuç 700'dür."""
        busy = [[(600, 700), (540, 620), (650, 660)]]
        self.assertEqual(earliest_slot(busy, 30, 540, 1020), 700)

    def test_gun_oncesi_aralik_yok_sayilir(self):
        """Gün başlangıcından önce biten meşgul aralık yok sayılır; 540'ta başlanır."""
        self.assertEqual(earliest_slot([[(0, 540)]], 30, 540, 1020), 540)

    def test_gun_ici_parca_mesgul_sayilir(self):
        """Gün içindeki parça meşguldür: 500-560 aralığında 540-560 dolu olduğundan sonuç 560'tır."""
        self.assertEqual(earliest_slot([[(500, 560)]], 30, 540, 1020), 560)

    def test_gun_sonu_asilmaz(self):
        """Toplantı day_end'i aşamaz: 540-1000 meşgulken 30 dakika için başlangıç yoktur (None)."""
        self.assertIsNone(earliest_slot([[(540, 1000)]], 30, 540, 1020))

    def test_gun_sonuna_kadar_kabul(self):
        """Toplantı tam day_end'de biterse kabul edilir: 540-1000 meşgulken 20 dakika 1000'de başlar."""
        self.assertEqual(earliest_slot([[(540, 1000)]], 20, 540, 1020), 1000)

    def test_tam_sigar_bulunur(self):
        """Süre tam pencereye sığarsa (540-600, 60 dk) başlangıç 540 döner."""
        self.assertEqual(earliest_slot([[]], 60, 540, 600), 540)

    def test_tam_sigar_asilirsa_none(self):
        """Süre pencereyi bir dakika aşarsa (540-600, 61 dk) sonuç None'dır."""
        self.assertIsNone(earliest_slot([[]], 61, 540, 600))

    def test_bulunamazsa_none(self):
        """Boşluklar 10 dakikadır; 15 dakikalık toplantı için başlangıç yoktur (None)."""
        busy = [[(540, 560), (570, 600)]]
        self.assertIsNone(earliest_slot(busy, 15, 540, 600))

    def test_tam_boşluk_kabul_edilir(self):
        """Aynı boşluk (560-570, 10 dk) tam süreye eşitse 560 döner."""
        busy = [[(540, 560), (570, 600)]]
        self.assertEqual(earliest_slot(busy, 10, 540, 600), 560)

    def test_sure_sifir_veya_negatifse_valueerror(self):
        """duration 1'den küçükse (0 ve -5) ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            earliest_slot([[]], 0, 540, 1020)
        with self.assertRaises(ValueError):
            earliest_slot([[]], -5, 540, 1020)

    def test_sure_bir_kabul_edilir(self):
        """duration tam 1 ise geçerlidir ve boş takvimde 540 döner."""
        self.assertEqual(earliest_slot([[]], 1, 540, 1020), 540)

    def test_gun_baslangic_bitisten_buyuk_veya_esitse_valueerror(self):
        """day_start >= day_end ise (600/600 ve 700/600) ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            earliest_slot([[]], 30, 600, 600)
        with self.assertRaises(ValueError):
            earliest_slot([[]], 30, 700, 600)

    def test_bir_dakikalik_gun_kabul_edilir(self):
        """day_start + 1 == day_end olan pencere geçerlidir; 1 dakikalık toplantı 540 döner."""
        self.assertEqual(earliest_slot([[]], 1, 540, 541), 540)


if __name__ == '__main__':
    unittest.main()
