import unittest

from tier_pricing import unit_price
from order_sheet import Order


class UnitPriceTests(unittest.TestCase):
    def test_qty_1_has_no_discount(self):
        """qty=1 icin indirim yok: unit_price(1000, 1) == 1000 olmali."""
        self.assertEqual(unit_price(1000, 1), 1000)

    def test_qty_9_has_no_discount(self):
        """qty=9 (10'un altinda) icin indirim yok: unit_price(1000, 9) == 1000 olmali."""
        self.assertEqual(unit_price(1000, 9), 1000)

    def test_qty_10_gets_10_percent(self):
        """qty=10 tam sinirda %10 indirim alir: unit_price(1000, 10) == 900 olmali."""
        self.assertEqual(unit_price(1000, 10), 900)

    def test_qty_49_gets_10_percent(self):
        """qty=49 (50'nin altinda) %10 indirim alir: unit_price(1000, 49) == 900 olmali."""
        self.assertEqual(unit_price(1000, 49), 900)

    def test_qty_50_gets_20_percent(self):
        """qty=50 tam sinirda %20 indirim alir: unit_price(1000, 50) == 800 olmali."""
        self.assertEqual(unit_price(1000, 50), 800)

    def test_qty_99_gets_20_percent(self):
        """qty=99 (100'un altinda) %20 indirim alir: unit_price(1000, 99) == 800 olmali."""
        self.assertEqual(unit_price(1000, 99), 800)

    def test_qty_100_gets_30_percent(self):
        """qty=100 tam sinirda %30 indirim alir: unit_price(1000, 100) == 700 olmali."""
        self.assertEqual(unit_price(1000, 100), 700)

    def test_qty_150_gets_30_percent(self):
        """qty=150 (100 ustu) %30 indirim alir: unit_price(1000, 150) == 700 olmali."""
        self.assertEqual(unit_price(1000, 150), 700)

    def test_discounted_price_rounds_down_at_10_percent(self):
        """%10 indirimde sonuc kurus olarak asagi yuvarlanir: unit_price(999, 10) == 899 olmali."""
        self.assertEqual(unit_price(999, 10), 899)

    def test_discounted_price_rounds_down_at_20_percent(self):
        """%20 indirimde sonuc asagi yuvarlanir: unit_price(333, 50) == 266 olmali."""
        self.assertEqual(unit_price(333, 50), 266)

    def test_discounted_price_rounds_down_at_30_percent(self):
        """%30 indirimde sonuc asagi yuvarlanir: unit_price(333, 100) == 233 olmali."""
        self.assertEqual(unit_price(333, 100), 233)

    def test_unit_price_337_50_returns_269(self):
        """unit_price(337, 50) 269 dondurmeli (%20 indirim 269.6, asagi yuvarlanir; 270 olmamali)."""
        self.assertEqual(unit_price(337, 50), 269)

    def test_unit_price_995_10_returns_895(self):
        """unit_price(995, 10) 895 dondurmeli (%10 indirim 895.5, asagi yuvarlanir; 896 olmamali)."""
        self.assertEqual(unit_price(995, 10), 895)

    def test_unit_price_floors_half_cent_case_5_10(self):
        """Yarim kurusta da asagi yuvarlanir: unit_price(5, 10) 4 dondurmeli (4.5 -> 4)."""
        self.assertEqual(unit_price(5, 10), 4)

    def test_base_zero_is_accepted(self):
        """base_cents=0 kabul edilir: unit_price(0, 1) == 0 olmali."""
        self.assertEqual(unit_price(0, 1), 0)

    def test_negative_base_raises_value_error(self):
        """base_cents=-1 icin ValueError firlatilmali."""
        with self.assertRaises(ValueError):
            unit_price(-1, 1)

    def test_qty_zero_raises_value_error(self):
        """qty=0 icin ValueError firlatilmali."""
        with self.assertRaises(ValueError):
            unit_price(1000, 0)

    def test_negative_qty_raises_value_error(self):
        """qty=-5 icin ValueError firlatilmali."""
        with self.assertRaises(ValueError):
            unit_price(1000, -5)


class OrderTests(unittest.TestCase):
    def test_single_line_total(self):
        """Tek satirda total, unit_price(taban, adet) * adet olmali: 'A',1000,2 -> 2000."""
        order = Order()
        order.add_line('A', 1000, 2)
        self.assertEqual(order.total(), 2000)

    def test_add_line_returns_none(self):
        """add_line deger dondurmez (None)."""
        order = Order()
        self.assertIsNone(order.add_line('A', 1000, 2))

    def test_same_sku_sums_quantities(self):
        """Ayni sku tekrar eklenince adetler toplanir: 'A',1000,5 + 'A',1000,5 -> adet 10, total 9000."""
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('A', 1000, 5)
        self.assertEqual(order.total(), 9000)

    def test_same_sku_combined_quantity_reaches_tier(self):
        """Birlesik adet indirim sinirina ulasirsa indirim uygulanir: 'A',1000,9 + 'A',1000,1 -> 9000."""
        order = Order()
        order.add_line('A', 1000, 9)
        order.add_line('A', 1000, 1)
        self.assertEqual(order.total(), 9000)

    def test_repeated_sku_keeps_first_base_price(self):
        """Tekrarlanan sku'da taban fiyat ilk eklenenin fiyatidir: 'A',1000,5 + 'A',2000,5 -> 9000."""
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('A', 2000, 5)
        self.assertEqual(order.total(), 9000)

    def test_different_skus_are_independent(self):
        """Farkli skular bagimsiz hesaplanir: 'A',1000,1 + 'B',500,2 -> 2000."""
        order = Order()
        order.add_line('A', 1000, 1)
        order.add_line('B', 500, 2)
        self.assertEqual(order.total(), 2000)

    def test_discount_applies_per_sku_total(self):
        """Indirim her sku'nun toplam adetine gore uygulanir: 'A',1000,10 -> 9000 ve 'B',1000,1 -> 1000, toplam 10000."""
        order = Order()
        order.add_line('A', 1000, 10)
        order.add_line('B', 1000, 1)
        self.assertEqual(order.total(), 10000)

    def test_large_order_line_gets_30_percent(self):
        """Adet 100 olan satirda total %30 indirimli olur: 'A',1000,100 -> 70000."""
        order = Order()
        order.add_line('A', 1000, 100)
        self.assertEqual(order.total(), 70000)

    def test_order_total_floors_discounted_unit_price(self):
        """Siparis toplami asagi yuvarlanmis birim fiyatla hesaplanir: 'A',337,50 -> 269*50 = 13450."""
        order = Order()
        order.add_line('A', 337, 50)
        self.assertEqual(order.total(), 13450)

    def test_order_total_floors_each_sku_separately(self):
        """Her sku ayri yuvarlanir: 'A',995,10 -> 895*10 = 8950 ve 'B',337,50 -> 13450, toplam 22400."""
        order = Order()
        order.add_line('A', 995, 10)
        order.add_line('B', 337, 50)
        self.assertEqual(order.total(), 22400)

    def test_empty_sku_raises_value_error(self):
        """Bos sku ('') ile add_line ValueError firlatmali."""
        order = Order()
        with self.assertRaises(ValueError):
            order.add_line('', 1000, 1)

    def test_empty_order_total_is_zero(self):
        """Satiri olmayan siparisin toplami 0 olmali."""
        self.assertEqual(Order().total(), 0)

    def test_add_line_accepts_negative_base_and_defers_error(self):
        """add_line negatif taban fiyati icin hata vermez; ValueError yalnizca total() cagrilinca firlar."""
        order = Order()
        order.add_line('A', -1, 1)
        with self.assertRaises(ValueError):
            order.total()

    def test_add_line_accepts_zero_qty_and_defers_error(self):
        """add_line qty=0 icin hata vermez; ValueError yalnizca total() cagrilinca firlar."""
        order = Order()
        order.add_line('A', 1000, 0)
        with self.assertRaises(ValueError):
            order.total()

    def test_remove_line_deletes_whole_line(self):
        """remove_line(sku) o satiri siler; diger satirlar toplamda kalir: 'A' silinince 'B',500,2 -> 1000."""
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('B', 500, 2)
        order.remove_line('A')
        self.assertEqual(order.total(), 1000)

    def test_remove_line_returns_none(self):
        """remove_line deger dondurmez (None)."""
        order = Order()
        order.add_line('A', 1000, 2)
        self.assertIsNone(order.remove_line('A'))

    def test_remove_line_drops_accumulated_quantity(self):
        """Silinen satirin birikmis adedi da gider: 'A',1000,5 iki kez eklenip silinince total 0 olur."""
        order = Order()
        order.add_line('A', 1000, 5)
        order.add_line('A', 1000, 5)
        order.remove_line('A')
        self.assertEqual(order.total(), 0)

    def test_remove_line_missing_sku_raises_key_error(self):
        """Satiri olmayan sku icin remove_line KeyError firlatmali."""
        order = Order()
        with self.assertRaises(KeyError):
            order.remove_line('A')

    def test_remove_line_unknown_sku_raises_key_error(self):
        """Siparişte olmayan 'B' silinmeye calisildiginda KeyError firlatmali, 'A' satiri etkilenmez."""
        order = Order()
        order.add_line('A', 1000, 1)
        with self.assertRaises(KeyError):
            order.remove_line('B')
        self.assertEqual(order.total(), 1000)

    def test_remove_line_empty_sku_raises_key_error(self):
        """Satiri olmayan bos sku ('') icin remove_line KeyError firlatmali."""
        order = Order()
        order.add_line('A', 1000, 1)
        with self.assertRaises(KeyError):
            order.remove_line('')

    def test_remove_same_line_twice_raises_key_error(self):
        """Ayni satir ikinci kez silinmeye calisilirsa KeyError firlatmali."""
        order = Order()
        order.add_line('A', 1000, 1)
        order.remove_line('A')
        with self.assertRaises(KeyError):
            order.remove_line('A')

    def test_readd_after_remove_uses_new_price_and_qty(self):
        """Silinen sku tekrar eklenince yeni taban fiyat ve adetle yeni satir acilir: 'A',2000,2 -> 4000."""
        order = Order()
        order.add_line('A', 1000, 5)
        order.remove_line('A')
        order.add_line('A', 2000, 2)
        self.assertEqual(order.total(), 4000)


if __name__ == '__main__':
    unittest.main()
