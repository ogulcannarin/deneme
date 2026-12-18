import unittest

from order_hub_stock import StockService
from order_hub_payment import PaymentService
from order_hub_orders import OrderService

PRICES = {'apple': 2, 'pear': 3}


def make_system(limit=None, apple=10, pear=10):
    stock = StockService()
    stock.add_stock('apple', apple)
    stock.add_stock('pear', pear)
    payments = PaymentService(limit=limit)
    orders = OrderService(stock, payments, PRICES)
    return stock, payments, orders


class StockTests(unittest.TestCase):
    def test_add_stock_accumulates(self):
        """Stok eklemeleri toplanir: add_stock('apple', 3) ve add_stock('apple', 2) sonrasi available('apple') 5 olur."""
        stock = StockService()
        stock.add_stock('apple', 3)
        stock.add_stock('apple', 2)
        self.assertEqual(stock.available('apple'), 5)

    def test_reserve_decrements_available(self):
        """reserve(1, {'apple': 4}) mevcut stoktan 4 dusurur; available('apple') 6 olur."""
        stock = StockService()
        stock.add_stock('apple', 10)
        stock.reserve(1, {'apple': 4})
        self.assertEqual(stock.available('apple'), 6)

    def test_reserve_more_than_available_raises_value_error(self):
        """Mevcut stoktan fazla reserve(1, {'apple': 4}) ValueError verir ve available('apple') 3 olarak kalir."""
        stock = StockService()
        stock.add_stock('apple', 3)
        with self.assertRaises(ValueError):
            stock.reserve(1, {'apple': 4})
        self.assertEqual(stock.available('apple'), 3)

    def test_reserve_exact_available_allowed(self):
        """reserve(1, {'apple': 3}) mevcut stogun tamami kadar kabul edilir; available('apple') 0 olur."""
        stock = StockService()
        stock.add_stock('apple', 3)
        stock.reserve(1, {'apple': 3})
        self.assertEqual(stock.available('apple'), 0)

    def test_release_restores_stock(self):
        """release(1) siparis 1'e ayrilan stogu geri ekler; available('apple') 5 olur."""
        stock = StockService()
        stock.add_stock('apple', 5)
        stock.reserve(1, {'apple': 5})
        stock.release(1)
        self.assertEqual(stock.available('apple'), 5)

    def test_multi_sku_reserve_is_all_or_nothing(self):
        """Birden fazla urunde biri yetersizse reserve ValueError verir ve hicbir urun rezerve edilmez."""
        stock = StockService()
        stock.add_stock('apple', 5)
        stock.add_stock('pear', 1)
        with self.assertRaises(ValueError):
            stock.reserve(1, {'apple': 2, 'pear': 2})
        self.assertEqual(stock.available('apple'), 5)
        self.assertEqual(stock.available('pear'), 1)


class PaymentTests(unittest.TestCase):
    def test_charge_without_limit_succeeds(self):
        """PaymentService() limitsiz: charge(1, 500) True doner ve is_paid(1) True olur."""
        payments = PaymentService()
        self.assertTrue(payments.charge(1, 500))
        self.assertTrue(payments.is_paid(1))

    def test_charge_equal_to_limit_accepted(self):
        """PaymentService(limit=100) icin charge(1, 100) True doner ve is_paid(1) True olur."""
        payments = PaymentService(limit=100)
        self.assertTrue(payments.charge(1, 100))
        self.assertTrue(payments.is_paid(1))

    def test_charge_above_limit_declined(self):
        """PaymentService(limit=100) icin charge(1, 101) False doner ve is_paid(1) False olur."""
        payments = PaymentService(limit=100)
        self.assertFalse(payments.charge(1, 101))
        self.assertFalse(payments.is_paid(1))

    def test_refund_marks_order_refunded(self):
        """Odenmis siparisin refund(1) sonrasi is_refunded(1) True, is_paid(1) False olur."""
        payments = PaymentService()
        payments.charge(1, 500)
        payments.refund(1)
        self.assertTrue(payments.is_refunded(1))
        self.assertFalse(payments.is_paid(1))

    def test_refund_unknown_order_raises_key_error(self):
        """Hic odemesi olmayan 99 numarali siparisin refund(99) cagrisi KeyError verir."""
        payments = PaymentService()
        with self.assertRaises(KeyError):
            payments.refund(99)


class OrderTests(unittest.TestCase):
    def test_create_order_paid_with_total(self):
        """create_order(items) items sku->miktar sozlugu alir, ilk siparis id 1, odeme basariliysa status 'paid' ve total 7 olur."""
        stock, payments, orders = make_system()
        order = orders.create_order({'apple': 2, 'pear': 1})
        self.assertEqual(order.status, 'paid')
        self.assertEqual(order.total, 2 * 2 + 1 * 3)
        self.assertTrue(payments.is_paid(order.id))

    def test_create_order_reserves_stock(self):
        """create_order({'apple': 2, 'pear': 1}) basarili oldugunda available('apple') 8, available('pear') 9 olur."""
        stock, payments, orders = make_system()
        orders.create_order({'apple': 2, 'pear': 1})
        self.assertEqual(stock.available('apple'), 8)
        self.assertEqual(stock.available('pear'), 9)

    def test_insufficient_stock_raises_and_charges_nothing(self):
        """create_order(items) yetersiz stokta ValueError verir; ilk siparis id 1'dir, stok degismez ve is_paid(1) False olur."""
        stock, payments, orders = make_system(apple=1)
        with self.assertRaises(ValueError):
            orders.create_order({'apple': 2})
        self.assertEqual(stock.available('apple'), 1)
        self.assertFalse(payments.is_paid(1))

    def test_payment_declined_cancels_order_and_restores_stock(self):
        """create_order(items) odeme reddedilince siparis status 'cancelled' olur, id ile is_paid False, stok geri birakilir."""
        stock, payments, orders = make_system(limit=5)
        order = orders.create_order({'apple': 2, 'pear': 1})
        self.assertEqual(order.status, 'cancelled')
        self.assertFalse(payments.is_paid(order.id))
        self.assertEqual(stock.available('apple'), 10)
        self.assertEqual(stock.available('pear'), 10)

    def test_total_equal_to_limit_is_paid(self):
        """create_order(items) toplami limit 7'ye tam esitse Order.total 7 ve status 'paid' olur."""
        stock, payments, orders = make_system(limit=7)
        order = orders.create_order({'apple': 2, 'pear': 1})
        self.assertEqual(order.total, 7)
        self.assertEqual(order.status, 'paid')

    def test_total_one_above_limit_is_cancelled(self):
        """create_order(items) toplami limit 6'nin bir fazlaysa (total 7) Order.status 'cancelled' olur."""
        stock, payments, orders = make_system(limit=6)
        order = orders.create_order({'apple': 2, 'pear': 1})
        self.assertEqual(order.total, 7)
        self.assertEqual(order.status, 'cancelled')

    def test_get_order_returns_current_status(self):
        """create_order({'apple': 1}) ile donen siparisin id'si ile get_order(id).status 'paid' olur."""
        stock, payments, orders = make_system()
        order = orders.create_order({'apple': 1})
        self.assertEqual(orders.get_order(order.id).status, 'paid')

    def test_cancel_paid_order_refunds_and_releases_stock(self):
        """create_order({'apple': 3}) ile odenen siparisin cancel_order(id) iade yapar, stogu geri verir ve status 'cancelled' olur."""
        stock, payments, orders = make_system()
        order = orders.create_order({'apple': 3})
        cancelled = orders.cancel_order(order.id)
        self.assertEqual(cancelled.status, 'cancelled')
        self.assertEqual(orders.get_order(order.id).status, 'cancelled')
        self.assertTrue(payments.is_refunded(order.id))
        self.assertEqual(stock.available('apple'), 10)

    def test_services_share_stock_across_orders(self):
        """Siparisler ayni stok servisini paylasir; create_order({'apple': 3}) ve ({'apple': 2}) sonrasi stok bitince create_order({'apple': 1}) ValueError verir."""
        stock, payments, orders = make_system(apple=5)
        orders.create_order({'apple': 3})
        orders.create_order({'apple': 2})
        with self.assertRaises(ValueError):
            orders.create_order({'apple': 1})
        self.assertEqual(stock.available('apple'), 0)


if __name__ == '__main__':
    unittest.main()
