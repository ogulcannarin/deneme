import unittest

from bulk_pricing import unit_price
from purchase_order import Order


class UnitPriceTests(unittest.TestCase):
    def test_adet_indirimi_yok_below_10(self):
        '''qty 1 ve 9 icin indirim yok: fiyat base_cents aynen doner.'''
        self.assertEqual(unit_price(1000, 1), 1000)
        self.assertEqual(unit_price(1000, 9), 1000)

    def test_yuzde_10_from_10_to_49(self):
        '''qty 10 ve 49 icin fiyat %10 indirimli olur (1000 -> 900).'''
        self.assertEqual(unit_price(1000, 10), 900)
        self.assertEqual(unit_price(1000, 49), 900)

    def test_yuzde_20_from_50(self):
        '''qty 50 ve 500 icin fiyat %20 indirimli olur (1000 -> 800).'''
        self.assertEqual(unit_price(1000, 50), 800)
        self.assertEqual(unit_price(1000, 500), 800)

    def test_kurus_asagi_yuvarlanir(self):
        '''999 kurus %10 indirimle 899, %20 indirimle 799 olur (tam sayi bolme ile asagi yuvarlama).'''
        self.assertEqual(unit_price(999, 10), 899)
        self.assertEqual(unit_price(999, 50), 799)

    def test_taban_fiyat_sifir_kabul(self):
        '''base_cents 0 kabul edilir ve 0 doner; qty 1 kabul edilir.'''
        self.assertEqual(unit_price(0, 1), 0)

    def test_negatif_taban_fiyat_valueerror(self):
        '''base_cents -1 icin ValueError firlatilir.'''
        with self.assertRaises(ValueError):
            unit_price(-1, 1)

    def test_qty_0_ve_negatif_valueerror(self):
        '''qty 0 ve -1 icin ValueError firlatilir.'''
        with self.assertRaises(ValueError):
            unit_price(1000, 0)
        with self.assertRaises(ValueError):
            unit_price(1000, -1)


class OrderTests(unittest.TestCase):
    def test_tek_satir_toplami(self):
        '''Tek satir: sku A, taban 1000, qty 10 icin toplam 9000 kurus (900 * 10).'''
        order = Order()
        order.add_line('A', 1000, 10)
        self.assertEqual(order.total(), 9000)

    def test_indirimsiz_satir_toplami(self):
        '''qty 9 olan satir indirimsiz hesaplanir: 1000 * 9 = 9000 kurus.'''
        order = Order()
        order.add_line('A', 1000, 9)
        self.assertEqual(order.total(), 9000)

    def test_birden_fazla_satir_toplami(self):
        '''A (1000, qty 10) ve B (500, qty 2) icin toplam 9000 + 1000 = 10000 kurus.'''
        order = Order()
        order.add_line('A', 1000, 10)
        order.add_line('B', 500, 2)
        self.assertEqual(order.total(), 10000)

    def test_ayni_sku_adetleri_toplar(self):
        '''Ayni sku iki kez eklenince adetler toplanir: 5 + 6 = 11, toplam 900 * 11 = 9900 kurus.'''
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('A', 1000, 6)
        self.assertEqual(order.total(), 9900)

    def test_ayni_sku_ilk_taban_fiyati_kalir(self):
        '''Ayni sku icin sonraki base_cents yok sayilir: taban 1000 kalir, adet 5 + 5 = 10, toplam 9000 kurus.'''
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('A', 2000, 5)
        self.assertEqual(order.total(), 9000)

    def test_birlesik_adet_indirim_esigini_gecer(self):
        '''Ayni sku 9 + 1 = 10 adet eder ve %10 indirim uygulanir: 1000 * 10 -> 9000 kurus.'''
        order = Order()
        order.add_line('A', 1000, 9)
        order.add_line('A', 1000, 1)
        self.assertEqual(order.total(), 9000)

    def test_toplam_birim_fiyati_kullanir(self):
        '''Toplam, unit_price(taban, toplam adet) * toplam adet ile hesaplanir: 999 kurus, 10 adet icin 8990.'''
        order = Order()
        order.add_line('C', 999, 10)
        self.assertEqual(order.total(), 8990)

    def test_bos_sku_valueerror(self):
        '''sku bos metin ise add_line ValueError firlatir.'''
        order = Order()
        with self.assertRaises(ValueError):
            order.add_line('', 1000, 1)


if __name__ == '__main__':
    unittest.main()
