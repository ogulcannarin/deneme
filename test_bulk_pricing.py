import unittest

from bulk_pricing import unit_price
from purchase_order import Order


class UnitPriceDiscountTest(unittest.TestCase):
    def test_no_discount_below_10(self):
        'unit_price(1000, 9) gives 1000: no discount below qty 10.'
        self.assertEqual(unit_price(1000, 9), 1000)

    def test_discount_10_at_boundary(self):
        'unit_price gives 900 for base 1000 at qty 10 and at qty 49 (10 percent discount from qty 10 up to 49).'
        self.assertEqual(unit_price(1000, 10), 900)
        self.assertEqual(unit_price(1000, 49), 900)

    def test_discount_20_at_50(self):
        'unit_price gives 800 for base 1000 at qty 50 (20 percent discount from qty 50).'
        self.assertEqual(unit_price(1000, 50), 800)

    def test_floor_rounding(self):
        'unit_price(999, 10) gives 899: the discounted unit price is floored to whole cents.'
        self.assertEqual(unit_price(999, 10), 899)

    def test_zero_base_allowed(self):
        'unit_price(0, 1) gives 0: base_cents 0 is accepted.'
        self.assertEqual(unit_price(0, 1), 0)

    def test_negative_base_error(self):
        'unit_price(-1, 1) raises ValueError: base_cents below 0 is rejected.'
        with self.assertRaises(ValueError):
            unit_price(-1, 1)

    def test_qty_zero_error(self):
        'unit_price(100, 0) raises ValueError, while unit_price(100, 1) gives 100: qty below 1 is rejected, qty 1 accepted.'
        with self.assertRaises(ValueError):
            unit_price(100, 0)
        self.assertEqual(unit_price(100, 1), 100)


class OrderTotalTest(unittest.TestCase):
    def test_order_empty_total_zero(self):
        'A new Order with no lines has total() equal to 0.'
        self.assertEqual(Order().total(), 0)

    def test_single_line(self):
        'add_line("a", 1000, 2) then total() gives 2000 when no discount applies.'
        order = Order()
        order.add_line('a', 1000, 2)
        self.assertEqual(order.total(), 2000)

    def test_line_discount_applied(self):
        'add_line("a", 1000, 10) then total() gives 9000: the line uses the 10 percent unit price times quantity.'
        order = Order()
        order.add_line('a', 1000, 10)
        self.assertEqual(order.total(), 9000)

    def test_same_sku_sums_qty(self):
        'Adding sku "a" twice with qty 5 each gives total() 9000: quantities are summed (10 units at 900).'
        order = Order()
        order.add_line('a', 1000, 5)
        order.add_line('a', 1000, 5)
        self.assertEqual(order.total(), 9000)

    def test_same_sku_keeps_first_base(self):
        'Adding sku "a" with base 1000 then base 500, qty 1 each, gives total() 2000: the first base price is kept.'
        order = Order()
        order.add_line('a', 1000, 1)
        order.add_line('a', 500, 1)
        self.assertEqual(order.total(), 2000)

    def test_multiple_skus_summed(self):
        'Lines "a" (1000 x 10) and "b" (200 x 1) give total() 9200: each line is priced separately and summed.'
        order = Order()
        order.add_line('a', 1000, 10)
        order.add_line('b', 200, 1)
        self.assertEqual(order.total(), 9200)

    def test_empty_sku_error(self):
        'add_line("", 100, 1) raises ValueError: an empty sku is rejected.'
        order = Order()
        with self.assertRaises(ValueError):
            order.add_line('', 100, 1)


if __name__ == '__main__':
    unittest.main()
