import unittest
from order_flow import Order, OrderError


def make():
    return Order('o1', {'A': (2, 500), 'B': (1, 1000)})


def paid():
    o = make()
    o.pay(2000)
    return o


class TestOrderFlow(unittest.TestCase):

    def test_new_order_status_is_created(self):
        'A new order has status created.'
        self.assertEqual(make().status, 'created')

    def test_status_is_read_only(self):
        'Assigning to status raises AttributeError.'
        o = make()
        with self.assertRaises(AttributeError):
            o.status = 'paid'

    def test_empty_items_raises_value_error(self):
        'Order with empty items raises ValueError.'
        with self.assertRaises(ValueError):
            Order('o1', {})

    def test_zero_quantity_raises_value_error(self):
        'A quantity of 0 raises ValueError.'
        with self.assertRaises(ValueError):
            Order('o1', {'A': (0, 100)})

    def test_negative_quantity_raises_value_error(self):
        'A quantity of -1 raises ValueError.'
        with self.assertRaises(ValueError):
            Order('o1', {'A': (-1, 100)})

    def test_quantity_one_accepted(self):
        'A quantity of 1 is accepted and the order status is created.'
        self.assertEqual(Order('o1', {'A': (1, 100)}).status, 'created')

    def test_negative_price_raises_value_error(self):
        'A unit price of -1 cents raises ValueError.'
        with self.assertRaises(ValueError):
            Order('o1', {'A': (1, -1)})

    def test_zero_price_accepted(self):
        'A unit price of 0 is accepted and gives a total of 0.'
        self.assertEqual(Order('o1', {'A': (3, 0)}).total(), 0)

    def test_total_sums_quantity_times_price(self):
        'total() returns the sum of quantity times unit price: 2*500 + 1*1000 = 2000.'
        self.assertEqual(make().total(), 2000)

    def test_order_error_is_specific_exception(self):
        'OrderError is a specific class, not Exception or BaseException itself.'
        self.assertNotIn(OrderError, (Exception, BaseException))

    def test_history_starts_created(self):
        'A new order has history [created].'
        self.assertEqual(make().history(), ['created'])

    def test_refunded_starts_zero(self):
        'A new order has refunded() equal to 0.'
        self.assertEqual(make().refunded(), 0)

    def test_pay_exact_total_sets_paid(self):
        'pay(2000) in status created sets status to paid.'
        o = make()
        o.pay(2000)
        self.assertEqual(o.status, 'paid')

    def test_pay_float_equal_total_accepted(self):
        'pay(2000.0) for a total of 2000 is accepted and sets status to paid.'
        o = make()
        o.pay(2000.0)
        self.assertEqual(o.status, 'paid')

    def test_pay_wrong_amount_raises_value_error(self):
        'pay with an amount one below or one above total raises ValueError.'
        o = make()
        with self.assertRaises(ValueError):
            o.pay(1999)
        with self.assertRaises(ValueError):
            o.pay(2001)

    def test_pay_wrong_amount_leaves_order_unchanged(self):
        'After pay(1) on a total of 2000 fails, status is created and history is [created].'
        o = make()
        with self.assertRaises(ValueError):
            o.pay(1)
        self.assertEqual(o.status, 'created')
        self.assertEqual(o.history(), ['created'])

    def test_pay_when_paid_raises_order_error(self):
        'pay on a paid order raises OrderError.'
        o = paid()
        with self.assertRaises(OrderError):
            o.pay(2000)

    def test_pay_when_cancelled_raises_order_error(self):
        'pay on a cancelled order raises OrderError.'
        o = make()
        o.cancel()
        with self.assertRaises(OrderError):
            o.pay(2000)

    def test_ship_in_created_raises_order_error(self):
        'ship on a created order raises OrderError.'
        with self.assertRaises(OrderError):
            make().ship('A', 1)

    def test_ship_when_shipped_raises_order_error(self):
        'ship on a fully shipped order raises OrderError.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        with self.assertRaises(OrderError):
            o.ship('A', 1)

    def test_ship_unknown_sku_raises_key_error(self):
        'ship with an unknown SKU on a paid order raises KeyError.'
        with self.assertRaises(KeyError):
            paid().ship('Z', 1)

    def test_ship_zero_qty_raises_value_error(self):
        'ship with qty 0 raises ValueError.'
        with self.assertRaises(ValueError):
            paid().ship('A', 0)

    def test_ship_negative_qty_raises_value_error(self):
        'ship with qty -1 raises ValueError.'
        with self.assertRaises(ValueError):
            paid().ship('A', -1)

    def test_ship_over_ordered_raises_value_error(self):
        'ship 3 units of A when 2 were ordered raises ValueError.'
        with self.assertRaises(ValueError):
            paid().ship('A', 3)

    def test_ship_exact_ordered_quantity_allowed(self):
        'Shipping exactly the ordered 2 units of A is allowed and gives partially_shipped.'
        o = paid()
        o.ship('A', 2)
        self.assertEqual(o.status, 'partially_shipped')

    def test_ship_counts_earlier_shipments(self):
        'After shipping 1 of A, shipping 2 more of A raises ValueError.'
        o = paid()
        o.ship('A', 1)
        with self.assertRaises(ValueError):
            o.ship('A', 2)

    def test_reship_returned_units_counts_against_ordered(self):
        'After shipping 2 of A and returning 1, shipping 1 more of A raises ValueError because returned units still count as shipped.'
        o = paid()
        o.ship('A', 2)
        o.return_items('A', 1)
        with self.assertRaises(ValueError):
            o.ship('A', 1)

    def test_ship_partial_sets_partially_shipped(self):
        'After shipping 1 of 2 units of A, status is partially_shipped.'
        o = paid()
        o.ship('A', 1)
        self.assertEqual(o.status, 'partially_shipped')

    def test_ship_all_units_sets_shipped(self):
        'Shipping all ordered units of A and B sets status shipped after the last call, not before.'
        o = paid()
        o.ship('A', 2)
        self.assertEqual(o.status, 'partially_shipped')
        o.ship('B', 1)
        self.assertEqual(o.status, 'shipped')

    def test_ship_failed_call_leaves_order_unchanged(self):
        'A failed ship(A, 3) leaves status paid and history unchanged; later ship(A,2), ship(B,1) reach shipped.'
        o = paid()
        with self.assertRaises(ValueError):
            o.ship('A', 3)
        self.assertEqual(o.status, 'paid')
        self.assertEqual(o.history(), ['created', 'paid'])
        o.ship('A', 2)
        o.ship('B', 1)
        self.assertEqual(o.status, 'shipped')

    def test_history_not_duplicated_on_partial_ship(self):
        'Two partial ship calls add partially_shipped to history only once.'
        o = paid()
        o.ship('A', 1)
        o.ship('A', 1)
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped'])

    def test_cancel_created_sets_cancelled_refunds_nothing(self):
        'cancel on a created order sets status cancelled and refunded stays 0.'
        o = make()
        o.cancel()
        self.assertEqual(o.status, 'cancelled')
        self.assertEqual(o.refunded(), 0)

    def test_cancel_paid_refunds_total(self):
        'cancel on a paid order sets status cancelled and refunds the whole total 2000.'
        o = paid()
        o.cancel()
        self.assertEqual(o.status, 'cancelled')
        self.assertEqual(o.refunded(), 2000)

    def test_cancel_partially_shipped_raises_order_error(self):
        'cancel on a partially shipped order raises OrderError.'
        o = paid()
        o.ship('A', 1)
        with self.assertRaises(OrderError):
            o.cancel()

    def test_cancel_cancelled_raises_order_error(self):
        'cancel on a cancelled order raises OrderError.'
        o = make()
        o.cancel()
        with self.assertRaises(OrderError):
            o.cancel()

    def test_cancel_failed_leaves_unchanged(self):
        'A failed cancel on a partially shipped order leaves status, refunded and history unchanged.'
        o = paid()
        o.ship('A', 1)
        with self.assertRaises(OrderError):
            o.cancel()
        self.assertEqual(o.status, 'partially_shipped')
        self.assertEqual(o.refunded(), 0)
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped'])

    def test_return_in_paid_raises_order_error(self):
        'return_items on a paid order with no shipments raises OrderError.'
        with self.assertRaises(OrderError):
            paid().return_items('A', 1)

    def test_return_unknown_sku_raises_key_error(self):
        'return_items with an unknown SKU on a shipped order raises KeyError.'
        o = paid()
        o.ship('A', 2)
        with self.assertRaises(KeyError):
            o.return_items('Z', 1)

    def test_return_zero_qty_raises_value_error(self):
        'return_items with qty 0 raises ValueError.'
        o = paid()
        o.ship('A', 2)
        with self.assertRaises(ValueError):
            o.return_items('A', 0)

    def test_return_more_than_shipped_raises_value_error(self):
        'Returning 2 units of A when only 1 was shipped raises ValueError.'
        o = paid()
        o.ship('A', 1)
        with self.assertRaises(ValueError):
            o.return_items('A', 2)

    def test_return_counts_only_unreturned(self):
        'After shipping 2 of A and returning 1, returning 2 more of A raises ValueError.'
        o = paid()
        o.ship('A', 2)
        o.return_items('A', 1)
        with self.assertRaises(ValueError):
            o.return_items('A', 2)

    def test_return_refunds_unit_price(self):
        'Returning 1 unit of A (unit price 500) refunds 500.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        o.return_items('A', 1)
        self.assertEqual(o.refunded(), 500)

    def test_partial_return_keeps_status(self):
        'A partial return from shipped keeps status shipped and history unchanged.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        o.return_items('A', 1)
        self.assertEqual(o.status, 'shipped')
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped', 'shipped'])

    def test_partial_return_in_partially_shipped_keeps_status(self):
        'A partial return from partially_shipped keeps status partially_shipped and history unchanged.'
        o = paid()
        o.ship('A', 2)
        o.return_items('A', 1)
        self.assertEqual(o.status, 'partially_shipped')
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped'])

    def test_full_return_sets_returned(self):
        'Returning every ordered unit sets status returned and refunded equals the total 2000.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        o.return_items('A', 2)
        o.return_items('B', 1)
        self.assertEqual(o.status, 'returned')
        self.assertEqual(o.refunded(), 2000)

    def test_returned_order_cannot_be_returned_again(self):
        'return_items on a returned order raises OrderError.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        o.return_items('A', 2)
        o.return_items('B', 1)
        with self.assertRaises(OrderError):
            o.return_items('A', 1)

    def test_return_failed_leaves_unchanged(self):
        'A failed return of 2 units of A (only 1 shipped) leaves refunded, status and history unchanged.'
        o = paid()
        o.ship('A', 1)
        with self.assertRaises(ValueError):
            o.return_items('A', 2)
        self.assertEqual(o.refunded(), 0)
        self.assertEqual(o.status, 'partially_shipped')
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped'])

    def test_history_records_each_change(self):
        'History records created, paid, partially_shipped, shipped, returned in order.'
        o = paid()
        o.ship('A', 2)
        o.ship('B', 1)
        o.return_items('A', 2)
        o.return_items('B', 1)
        self.assertEqual(o.history(), ['created', 'paid', 'partially_shipped', 'shipped', 'returned'])
