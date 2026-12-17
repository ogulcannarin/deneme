import datetime
import unittest

from catalog import Catalog
from stock import Stock, InsufficientStock
from pricing import price, Customer
from orders import OrderBook, InvalidTransition
from shipping import shipping_fee
from audit_log import AuditLog
from reports import top_products, daily_revenue, low_stock
from importer import import_orders

BIG = 10 ** 9
A = 'AAA-0001'
B = 'BBB-0002'
HDR = 'request_id;customer_id;sku;qty'
NL = chr(10)


def new_book():
    cat = Catalog()
    st = Stock()
    log = AuditLog()
    return cat, st, log, OrderBook(cat, st, log)


def stocked(cat, st, sku, unit_price=1000, weight=500, qty=100):
    cat.add(sku, 'Item ' + sku, unit_price, weight)
    st.receive(sku, qty, 'L1', BIG)


def coupon(percent, min_total=0, valid_until=BIG):
    return {'code': 'X', 'percent': percent, 'min_total': min_total, 'valid_until': valid_until}


def utc_ts(year, month, day, hour, minute, second=0):
    dt = datetime.datetime(year, month, day, hour, minute, second, tzinfo=datetime.timezone.utc)
    return int(dt.timestamp())


class FakeOrder:
    def __init__(self, state='delivered', items=(), totals=None, weight_g=1000, paid_at=None):
        self.state = state
        self.items = list(items)
        self.totals = totals
        self.weight_g = weight_g
        self.paid_at = paid_at


class CatalogTests(unittest.TestCase):
    def test_get_returns_fields(self):
        "add ile eklenen ürünü get, sku, name, unit_price, weight_g alanlarıyla ve retired=False olarak döndürmeli (örnek name: 'Elma')."
        cat = Catalog()
        cat.add(A, 'Elma', 1500, 250)
        p = cat.get(A)
        self.assertEqual(p.sku, A)
        self.assertEqual(p.name, 'Elma')
        self.assertEqual(p.unit_price, 1500)
        self.assertEqual(p.weight_g, 250)
        self.assertIs(p.retired, False)

    def test_get_unknown_sku_keyerror(self):
        'get of an unknown sku raises KeyError.'
        with self.assertRaises(KeyError):
            Catalog().get(A)

    def test_sku_format_rejected(self):
        'add rejects a sku not in the form AAA-0000 (three uppercase letters, hyphen, four digits) with ValueError; ZZZ-9999 is accepted.'
        cat = Catalog()
        for bad in ['aaa-0001', 'AAA-001', 'AAAA-0001', 'AAA0001', 'AA1-0001', 'AAA-00011', ' AAA-0001']:
            with self.subTest(sku=bad):
                with self.assertRaises(ValueError):
                    cat.add(bad, 'x', 100, 10)
        cat.add('ZZZ-9999', 'x', 100, 10)
        self.assertEqual(cat.get('ZZZ-9999').sku, 'ZZZ-9999')

    def test_duplicate_sku_rejected(self):
        'adding the same sku a second time raises ValueError.'
        cat = Catalog()
        cat.add(A, 'x', 100, 10)
        with self.assertRaises(ValueError):
            cat.add(A, 'y', 200, 20)

    def test_price_bounds_inclusive(self):
        "add unit_price 1 ve 5000000'i (sınırlar dahil) kabul etmeli; 0 ve 5000001 için (sku CCC-0003, CCC-0004) ValueError fırlatmalı."
        cat = Catalog()
        cat.add(A, 'a', 1, 10)
        cat.add(B, 'b', 5000000, 10)
        self.assertEqual(cat.get(A).unit_price, 1)
        self.assertEqual(cat.get(B).unit_price, 5000000)
        with self.assertRaises(ValueError):
            cat.add('CCC-0003', 'c', 0, 10)
        with self.assertRaises(ValueError):
            cat.add('CCC-0004', 'd', 5000001, 10)

    def test_weight_bounds_inclusive(self):
        "add weight_g 1 ve 30000'i (sınırlar dahil) kabul etmeli; 0 ve 30001 için (sku CCC-0003, CCC-0004) ValueError fırlatmalı."
        cat = Catalog()
        cat.add(A, 'a', 100, 1)
        cat.add(B, 'b', 100, 30000)
        self.assertEqual(cat.get(A).weight_g, 1)
        self.assertEqual(cat.get(B).weight_g, 30000)
        with self.assertRaises(ValueError):
            cat.add('CCC-0003', 'c', 100, 0)
        with self.assertRaises(ValueError):
            cat.add('CCC-0004', 'd', 100, 30001)

    def test_set_price_changes_and_checks_bounds(self):
        'set_price changes unit_price to 1 or 5000000; 0 and 5000001 raise ValueError and leave the price unchanged.'
        cat = Catalog()
        cat.add(A, 'a', 100, 10)
        cat.set_price(A, 1)
        self.assertEqual(cat.get(A).unit_price, 1)
        cat.set_price(A, 5000000)
        self.assertEqual(cat.get(A).unit_price, 5000000)
        with self.assertRaises(ValueError):
            cat.set_price(A, 0)
        with self.assertRaises(ValueError):
            cat.set_price(A, 5000001)
        self.assertEqual(cat.get(A).unit_price, 5000000)

    def test_set_price_unknown_keyerror(self):
        'set_price for an unknown sku raises KeyError.'
        with self.assertRaises(KeyError):
            Catalog().set_price(A, 100)

    def test_retire_keeps_product(self):
        "retire sonrası get aynı sku ve name ('Elma') ile ürünü döndürmeli ve retired alanı True olmalı."
        cat = Catalog()
        cat.add(A, 'Elma', 100, 10)
        cat.retire(A)
        p = cat.get(A)
        self.assertIs(p.retired, True)
        self.assertEqual(p.name, 'Elma')

    def test_retire_unknown_keyerror(self):
        'retire for an unknown sku raises KeyError.'
        with self.assertRaises(KeyError):
            Catalog().retire(A)

    def test_search_case_insensitive_sorted(self):
        "search('apple') büyük/küçük harf duyarsız eşleşen, satıştan kalkmamış ürün nesneleri listesi döndürmeli; sıra ad (Python string sıralaması), eşitlikte sku."
        cat = Catalog()
        cat.add(A, 'Apple Juice', 100, 10)
        cat.add(B, 'pineapple', 100, 10)
        cat.add('CCC-0003', 'Pear', 100, 10)
        cat.add('CCC-0004', 'Apple Pie', 100, 10)
        cat.add('CCC-0005', 'APPLE Juice', 100, 10)
        cat.retire('CCC-0004')
        got = [p.sku for p in cat.search('apple')]
        self.assertEqual(got, ['CCC-0005', 'AAA-0001', 'BBB-0002'])


class StockTests(unittest.TestCase):
    def test_receive_rejects_qty_below_one(self):
        'receive with qty 0 raises ValueError; qty 1 is accepted and available shows 1.'
        st = Stock()
        with self.assertRaises(ValueError):
            st.receive(A, 0, 'L1', BIG)
        st.receive(A, 1, 'L1', BIG)
        self.assertEqual(st.available(A, 0), 1)

    def test_same_lot_adds_quantity(self):
        'receiving the same lot of the same sku again with the same expiry adds to its quantity.'
        st = Stock()
        st.receive(A, 2, 'L1', 100)
        st.receive(A, 3, 'L1', 100)
        self.assertEqual(st.available(A, 0), 5)

    def test_same_lot_other_expiry_rejected(self):
        'receiving an existing lot with a different expires_at raises ValueError.'
        st = Stock()
        st.receive(A, 2, 'L1', 100)
        with self.assertRaises(ValueError):
            st.receive(A, 3, 'L1', 200)

    def test_available_expiry_boundary(self):
        "available(sku, now): expires_at==now olan lot dolmuş sayılmalı, now'dan 1 sn sonra dolan lot sayılmalı; bilinmeyen sku 'CCC-0003' için 0 dönmeli."
        st = Stock()
        st.receive(A, 5, 'L1', 100)
        st.receive(A, 3, 'L2', 101)
        self.assertEqual(st.available(A, 99), 8)
        self.assertEqual(st.available(A, 100), 3)
        self.assertEqual(st.available(A, 101), 0)
        self.assertEqual(st.available('CCC-0003', 0), 0)

    def test_available_subtracts_reservation(self):
        'available subtracts the quantity reserved by a live reservation.'
        st = Stock()
        st.receive(A, 10, 'L1', BIG)
        st.reserve('O1', A, 4, 0)
        self.assertEqual(st.available(A, 10), 6)

    def test_skus_sorted(self):
        'skus returns every received sku sorted.'
        st = Stock()
        st.receive(B, 1, 'L1', BIG)
        st.receive(A, 1, 'L1', BIG)
        self.assertEqual(st.skus(), [A, B])

    def test_reserve_earliest_expiry_first(self):
        'reserve takes quantity from the lot with the earliest expires_at first.'
        st = Stock()
        st.receive(A, 10, 'LATE', 1000)
        st.receive(A, 5, 'EARLY', 500)
        st.reserve('O1', A, 5, 0)
        self.assertEqual(st.available(A, 600), 10)

    def test_reserve_several_skus_for_order(self):
        'one order can reserve several skus; each sku availability drops by its reserved quantity.'
        st = Stock()
        st.receive(A, 10, 'L1', BIG)
        st.receive(B, 10, 'L1', BIG)
        st.reserve('O1', A, 3, 0)
        st.reserve('O1', B, 2, 0)
        self.assertEqual(st.available(A, 0), 7)
        self.assertEqual(st.available(B, 0), 8)

    def test_insufficient_stock_changes_nothing(self):
        'reserve beyond the available quantity raises InsufficientStock and leaves availability unchanged; InsufficientStock is a ValueError.'
        self.assertTrue(issubclass(InsufficientStock, ValueError))
        st = Stock()
        st.receive(A, 10, 'L1', BIG)
        with self.assertRaises(InsufficientStock):
            st.reserve('O1', A, 11, 0)
        self.assertEqual(st.available(A, 0), 10)
        st.reserve('O2', A, 10, 0)
        self.assertEqual(st.available(A, 0), 0)

    def test_reservation_drops_at_900(self):
        'a reservation made at 100 is still live at 999 and drops at exactly 1000, returning its quantity.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.reserve('O1', A, 5, 100)
        self.assertEqual(st.available(A, 999), 0)
        self.assertEqual(st.available(A, 1000), 5)

    def test_confirm_makes_permanent(self):
        'confirm of a live order returns True and its reservation no longer drops after 900 seconds.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.reserve('O1', A, 5, 0)
        self.assertIs(st.confirm('O1', 100), True)
        self.assertEqual(st.available(A, 5000), 0)

    def test_confirm_dropped_order_false(self):
        'confirm of an order whose reservation has dropped returns False and does not reserve again.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.reserve('O1', A, 5, 0)
        self.assertIs(st.confirm('O1', 900), False)
        self.assertEqual(st.available(A, 900), 5)

    def test_confirm_all_or_nothing_partial_drop(self):
        'if any reservation of the order has dropped, confirm returns False and the live reservations stay non-permanent.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.receive(B, 5, 'L1', BIG)
        st.reserve('O1', A, 2, 0)
        st.reserve('O1', B, 2, 500)
        self.assertIs(st.confirm('O1', 950), False)
        self.assertEqual(st.available(B, 1399), 3)
        self.assertEqual(st.available(B, 1400), 5)

    def test_confirm_unknown_false(self):
        'confirm of an unknown order returns False.'
        self.assertIs(Stock().confirm('NOPE', 0), False)

    def test_release_returns_reserved_quantity(self):
        'release returns True and gives back the reserved quantity, for live and for confirmed reservations.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.reserve('O1', A, 3, 0)
        self.assertIs(st.release('O1'), True)
        self.assertEqual(st.available(A, 1), 5)
        st.reserve('O2', A, 2, 2)
        self.assertIs(st.confirm('O2', 3), True)
        self.assertIs(st.release('O2'), True)
        self.assertEqual(st.available(A, 4), 5)

    def test_release_unknown_false(self):
        'release of an unknown order returns False without raising.'
        self.assertIs(Stock().release('NOPE'), False)

    def test_release_after_drop_false(self):
        'once the reservation has dropped (observed by available at 900), release of that order returns False.'
        st = Stock()
        st.receive(A, 5, 'L1', BIG)
        st.reserve('O1', A, 5, 0)
        self.assertEqual(st.available(A, 900), 5)
        self.assertIs(st.release('O1'), False)


class PricingTests(unittest.TestCase):
    def test_plain_price_and_vat(self):
        'without discounts subtotal is qty times unit_price, vat is 20 percent of it, total is subtotal plus vat.'
        r = price([(A, 9, 1000)], Customer('C1'), None, 0)
        self.assertEqual(r['subtotal'], 9000)
        self.assertEqual(r['discount'], 0)
        self.assertEqual(r['vat'], 1800)
        self.assertEqual(r['total'], 10800)
        self.assertIs(r['coupon_applied'], False)

    def test_line_discount_boundaries(self):
        'quantity 9 gets no line discount, 10 gets 5 percent, 49 gets 5 percent, 50 gets 12 percent of the line total.'
        c = Customer('C1')
        self.assertEqual(price([(A, 9, 1001)], c, None, 0)['discount'], 0)
        self.assertEqual(price([(A, 10, 1001)], c, None, 0)['discount'], 500)
        self.assertEqual(price([(A, 49, 100)], c, None, 0)['discount'], 245)
        self.assertEqual(price([(A, 50, 100)], c, None, 0)['discount'], 600)

    def test_line_discounts_do_not_combine(self):
        'a 50 unit line gets 12 percent only (600 on 5000), not 17 percent.'
        r = price([(A, 50, 100)], Customer('C1'), None, 0)
        self.assertEqual(r['discount'], 600)

    def test_each_line_discount_floored(self):
        'each line discount is floored separately: 500 (from 500.5) and 501 (from 501.5) sum to 1001.'
        r = price([(A, 10, 1001), (B, 10, 1003)], Customer('C1'), None, 0)
        self.assertEqual(r['discount'], 1001)

    def test_gold_extra_three_percent(self):
        'a gold customer gets 3 percent of the amount after line discounts, floored: 299 on 9999.'
        r = price([(A, 1, 9999)], Customer('G1', 'gold'), None, 0)
        self.assertEqual(r['subtotal'], 9999)
        self.assertEqual(r['discount'], 299)
        self.assertEqual(r['vat'], 1940)
        self.assertEqual(r['total'], 11640)

    def test_no_gold_for_standard(self):
        'a customer created without tier has tier standard and gets no gold discount.'
        c = Customer('C1')
        self.assertEqual(c.tier, 'standard')
        self.assertEqual(price([(A, 1, 10000)], c, None, 0)['discount'], 0)

    def test_coupon_percent_after_line_discount(self):
        'the coupon percent applies to the amount after line discounts: 500 plus 10 percent of 9510 is 1451.'
        r = price([(A, 10, 1001)], Customer('C1'), coupon(10), 0)
        self.assertEqual(r['discount'], 1451)
        self.assertIs(r['coupon_applied'], True)

    def test_coupon_min_total(self):
        'a coupon is ignored when subtotal is below min_total and applied when subtotal equals min_total.'
        r = price([(A, 1, 999)], Customer('C1'), coupon(10, 1000), 0)
        self.assertEqual(r['discount'], 0)
        self.assertIs(r['coupon_applied'], False)
        r = price([(A, 1, 1000)], Customer('C1'), coupon(10, 1000), 0)
        self.assertEqual(r['discount'], 100)
        self.assertIs(r['coupon_applied'], True)

    def test_coupon_valid_until_edge(self):
        'a coupon applies at now equal to valid_until and is ignored at now one second later.'
        r = price([(A, 1, 1000)], Customer('C1'), coupon(10, 0, 100), 100)
        self.assertEqual(r['discount'], 100)
        r = price([(A, 1, 1000)], Customer('C1'), coupon(10, 0, 100), 101)
        self.assertEqual(r['discount'], 0)
        self.assertIs(r['coupon_applied'], False)

    def test_coupon_vs_gold_cheaper_applies(self):
        'coupon and gold never combine: the larger discount applies; coupon_applied is True only when the coupon was used.'
        g = Customer('G1', 'gold')
        r = price([(A, 1, 10000)], g, coupon(10), 0)
        self.assertEqual(r['discount'], 1000)
        self.assertIs(r['coupon_applied'], True)
        r = price([(A, 1, 10000)], g, coupon(2), 0)
        self.assertEqual(r['discount'], 300)
        self.assertIs(r['coupon_applied'], False)

    def test_coupon_wins_tie(self):
        'when coupon and gold discounts are equal (300 each) the coupon is applied.'
        r = price([(A, 1, 10000)], Customer('G1', 'gold'), coupon(3), 0)
        self.assertEqual(r['discount'], 300)
        self.assertIs(r['coupon_applied'], True)

    def test_vat_rounds_to_nearest(self):
        'vat is 20 percent of subtotal minus discount rounded to the nearest kurus: 1.8 gives 2, 0.8 gives 1.'
        r = price([(A, 1, 9)], Customer('C1'), None, 0)
        self.assertEqual(r['vat'], 2)
        self.assertEqual(r['total'], 11)
        r = price([(A, 1, 4)], Customer('C1'), None, 0)
        self.assertEqual(r['vat'], 1)
        self.assertEqual(r['total'], 5)

    def test_price_result_keys_and_integer_values(self):
        'price returns a dict with keys subtotal, discount, vat, total, coupon_applied; the money values are integers.'
        r = price([(A, 10, 1001)], Customer('C1'), None, 0)
        self.assertEqual(set(r.keys()), {'subtotal', 'discount', 'vat', 'total', 'coupon_applied'})
        for key in ['subtotal', 'discount', 'vat', 'total']:
            self.assertIs(type(r[key]), int)


class OrderTests(unittest.TestCase):
    def test_create_numbers_sequential(self):
        'create gives draft orders numbered S000001 then S000002.'
        cat, st, log, book = new_book()
        c = Customer('C1')
        self.assertEqual(book.create(c).id, 'S000001')
        o2 = book.create(c)
        self.assertEqual(o2.id, 'S000002')
        self.assertEqual(o2.state, 'draft')

    def test_order_initial_fields(self):
        'a new order has the given customer, state draft, totals None, paid_at None and refund_due 0.'
        cat, st, log, book = new_book()
        c = Customer('C1')
        o = book.create(c)
        self.assertIs(o.customer, c)
        self.assertEqual(o.state, 'draft')
        self.assertIsNone(o.totals)
        self.assertIsNone(o.paid_at)
        self.assertEqual(o.refund_due, 0)

    def test_add_item_merges_quantity(self):
        'adding the same product again adds to its quantity in the placed order.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 2)
        book.add_item(o.id, A, 3)
        placed = book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(placed.items, [(A, 5, 1000)])

    def test_add_item_distinct_limit(self):
        'an order holds at most 25 distinct products; the 26th raises ValueError and the order keeps its 25 items.'
        cat, st, log, book = new_book()
        skus = ['AAA-%04d' % i for i in range(1, 27)]
        for s in skus:
            stocked(cat, st, s, qty=1)
        o = book.create(Customer('C1'))
        for s in skus[:25]:
            book.add_item(o.id, s, 1)
        with self.assertRaises(ValueError):
            book.add_item(o.id, skus[25], 1)
        placed = book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(len(placed.items), 25)

    def test_add_item_qty_limit_accumulated(self):
        'the 1-999 limit applies to the accumulated quantity of a product in the order; 0 and 1000 in one call raise ValueError.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=999)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 500)
        book.add_item(o.id, A, 499)
        with self.assertRaises(ValueError):
            book.add_item(o.id, A, 1)
        placed = book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(placed.items, [(A, 999, 1000)])
        o2 = book.create(Customer('C1'))
        with self.assertRaises(ValueError):
            book.add_item(o2.id, A, 0)
        with self.assertRaises(ValueError):
            book.add_item(o2.id, A, 1000)

    def test_add_item_not_draft(self):
        'add_item on a placed order raises InvalidTransition, which is a ValueError.'
        self.assertTrue(issubclass(InvalidTransition, ValueError))
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 1)
        book.place(o.id, 'R1', 0, 'ops')
        with self.assertRaises(InvalidTransition):
            book.add_item(o.id, A, 1)

    def test_add_retired_rejected(self):
        'add_item of a retired product raises ValueError.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        cat.retire(A)
        o = book.create(Customer('C1'))
        with self.assertRaises(ValueError):
            book.add_item(o.id, A, 1)

    def test_retire_keeps_existing_order(self):
        'retiring a product does not change an order that already contains it.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 2)
        book.place(o.id, 'R1', 0, 'ops')
        cat.retire(A)
        self.assertEqual(book.get(o.id).items, [(A, 2, 1000)])
        self.assertEqual(book.get(o.id).state, 'placed')
        self.assertEqual(book.pay(o.id, 10, 'ops').state, 'paid')

    def test_place_freezes_prices_and_totals(self):
        'place stores the catalog prices, the price result and weight_g; a later price change does not change the order.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, unit_price=1000, weight=500)
        c = Customer('C1')
        o = book.create(c)
        book.add_item(o.id, A, 2)
        placed = book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(placed.items, [(A, 2, 1000)])
        self.assertEqual(placed.totals, price([(A, 2, 1000)], c, None, 0))
        self.assertEqual(placed.weight_g, 1000)
        cat.set_price(A, 2000)
        self.assertEqual(book.get(o.id).items, [(A, 2, 1000)])
        self.assertEqual(book.get(o.id).totals['subtotal'], 2000)

    def test_place_empty_valueerror(self):
        'place of an empty order raises ValueError.'
        cat, st, log, book = new_book()
        o = book.create(Customer('C1'))
        with self.assertRaises(ValueError):
            book.place(o.id, 'R1', 0, 'ops')

    def test_place_insufficient_stock_leaves_draft(self):
        'when one product lacks stock place raises InsufficientStock, the order stays draft and the other product is not reserved.'
        self.assertTrue(issubclass(InsufficientStock, ValueError))
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=5)
        cat.add(B, 'b', 1000, 10)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 1)
        book.add_item(o.id, B, 1)
        with self.assertRaises(InsufficientStock):
            book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(book.get(o.id).state, 'draft')
        self.assertEqual(st.available(A, 0), 5)

    def test_failed_place_not_recorded(self):
        'a place that failed with InsufficientStock is not stored under its request_id; after restock a retry with the same request_id places the order.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=1)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 2)
        with self.assertRaises(InsufficientStock):
            book.place(o.id, 'R1', 0, 'ops')
        st.receive(A, 5, 'L2', BIG)
        placed = book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(placed.id, o.id)
        self.assertEqual(placed.state, 'placed')

    def test_same_request_id_returns_first_order(self):
        'a second place with the same request_id changes nothing, returns the first order and writes no second log entry.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o1 = book.create(Customer('C1'))
        book.add_item(o1.id, A, 1)
        book.place(o1.id, 'R1', 0, 'ops')
        o2 = book.create(Customer('C1'))
        book.add_item(o2.id, A, 1)
        r = book.place(o2.id, 'R1', 5, 'ops')
        self.assertEqual(r.id, o1.id)
        self.assertEqual(book.get(o2.id).state, 'draft')
        self.assertEqual(len(log.entries()), 1)
        self.assertEqual(st.available(A, 5), 99)

    def test_pay_makes_permanent_and_sets_paid_at(self):
        'pay sets state paid and paid_at to now, and the reservation stays after 900 seconds.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=10)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 4)
        book.place(o.id, 'R1', 0, 'ops')
        paid = book.pay(o.id, 100, 'ops')
        self.assertEqual(paid.state, 'paid')
        self.assertEqual(paid.paid_at, 100)
        self.assertEqual(st.available(A, 5000), 6)

    def test_pay_after_drop_keeps_placed(self):
        'pay after the reservation dropped raises ValueError and the order stays placed.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 1)
        book.place(o.id, 'R1', 0, 'ops')
        with self.assertRaises(ValueError):
            book.pay(o.id, 900, 'ops')
        self.assertEqual(book.get(o.id).state, 'placed')

    def test_pack_ship_deliver(self):
        'pack, ship and deliver each return the order in the next state, following paid.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 1)
        book.place(o.id, 'R1', 0, 'ops')
        self.assertEqual(book.pay(o.id, 1, 'ops').state, 'paid')
        self.assertEqual(book.pack(o.id, 2, 'ops').state, 'packed')
        self.assertEqual(book.ship(o.id, 3, 'ops').state, 'shipped')
        self.assertEqual(book.deliver(o.id, 4, 'ops').state, 'delivered')

    def test_invalid_transitions(self):
        'transitions outside the state machine raise InvalidTransition.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        o = book.create(Customer('C1'))
        d = book.create(Customer('C1'))
        with self.assertRaises(InvalidTransition):
            book.pay(d.id, 0, 'ops')
        book.add_item(o.id, A, 1)
        book.place(o.id, 'R1', 0, 'ops')
        with self.assertRaises(InvalidTransition):
            book.pack(o.id, 1, 'ops')
        with self.assertRaises(InvalidTransition):
            book.deliver(o.id, 1, 'ops')
        book.pay(o.id, 1, 'ops')
        with self.assertRaises(InvalidTransition):
            book.ship(o.id, 2, 'ops')
        book.pack(o.id, 2, 'ops')
        book.ship(o.id, 3, 'ops')
        book.deliver(o.id, 4, 'ops')
        with self.assertRaises(InvalidTransition):
            book.cancel(o.id, 5, 'ops')

    def test_cancel_from_draft(self):
        'a draft order can be cancelled with refund_due 0.'
        cat, st, log, book = new_book()
        o = book.create(Customer('C1'))
        c = book.cancel(o.id, 1, 'ops')
        self.assertEqual(c.state, 'cancelled')
        self.assertEqual(c.refund_due, 0)

    def test_cancel_placed_refund_zero_releases(self):
        'cancelling a placed order sets refund_due 0 and returns its reserved stock.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=100)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 2)
        book.place(o.id, 'R1', 0, 'ops')
        c = book.cancel(o.id, 10, 'ops')
        self.assertEqual(c.state, 'cancelled')
        self.assertEqual(c.refund_due, 0)
        self.assertEqual(st.available(A, 10), 100)

    def test_cancel_paid_refund_total(self):
        'cancelling a paid order sets refund_due to the order total and returns its stock.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=100)
        o = book.create(Customer('C1'))
        book.add_item(o.id, A, 2)
        placed = book.place(o.id, 'R1', 0, 'ops')
        book.pay(o.id, 10, 'ops')
        c = book.cancel(o.id, 20, 'ops')
        self.assertEqual(c.refund_due, placed.totals['total'])
        self.assertEqual(st.available(A, 20), 100)

    def test_unknown_order_keyerror(self):
        'every operation on an unknown order id raises KeyError.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        ops = [
            lambda: book.get('S999999'),
            lambda: book.add_item('S999999', A, 1),
            lambda: book.place('S999999', 'R9', 0, 'ops'),
            lambda: book.pay('S999999', 0, 'ops'),
            lambda: book.pack('S999999', 0, 'ops'),
            lambda: book.ship('S999999', 0, 'ops'),
            lambda: book.deliver('S999999', 0, 'ops'),
            lambda: book.cancel('S999999', 0, 'ops'),
        ]
        for op in ops:
            with self.assertRaises(KeyError):
                op()

    def test_get_returns_order(self):
        'get returns the same order object that create returned.'
        cat, st, log, book = new_book()
        o = book.create(Customer('C1'))
        self.assertIs(book.get(o.id), o)

    def test_state_changes_logged_failures_not_logged(self):
        'Her durum değişimi entries() listesinde order_id, old, new, actor, now alanlı sözlük olarak yer almalı; entries() bir liste döndürmeli; oluşturma ve başarısız işlemler yazılmamalı.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=100)
        o = book.create(Customer('C1'))
        self.assertEqual(len(log.entries()), 0)
        book.add_item(o.id, A, 1)
        book.place(o.id, 'R1', 0, 'ops')
        entries = log.entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['order_id'], o.id)
        self.assertEqual(entries[0]['old'], 'draft')
        self.assertEqual(entries[0]['new'], 'placed')
        self.assertEqual(entries[0]['actor'], 'ops')
        self.assertEqual(entries[0]['now'], 0)
        book.pay(o.id, 5, 'ops')
        entries = log.entries()
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[1]['old'], 'placed')
        self.assertEqual(entries[1]['new'], 'paid')
        self.assertEqual(entries[1]['now'], 5)
        o2 = book.create(Customer('C1'))
        book.add_item(o2.id, A, 150)
        with self.assertRaises(InsufficientStock):
            book.place(o2.id, 'R2', 6, 'ops')
        self.assertEqual(len(log.entries()), 2)


class ShippingTests(unittest.TestCase):
    def test_fee_per_500g_above_1000(self):
        'fee is 4990 up to 1000 g and adds 750 for each started 500 g beyond 1000 g.'
        t = {'subtotal': 0, 'discount': 0}
        self.assertEqual(shipping_fee(FakeOrder(weight_g=1000, totals=t), 'Istanbul'), 4990)
        self.assertEqual(shipping_fee(FakeOrder(weight_g=1001, totals=t), 'Istanbul'), 5740)
        self.assertEqual(shipping_fee(FakeOrder(weight_g=1500, totals=t), 'Istanbul'), 5740)
        self.assertEqual(shipping_fee(FakeOrder(weight_g=1501, totals=t), 'Istanbul'), 6490)

    def test_fee_splits_boxes_over_30000(self):
        'an order over 30000 g is split into boxes of 30000 g with the remainder last, each box charged separately.'
        t = {'subtotal': 0, 'discount': 0}
        self.assertEqual(shipping_fee(FakeOrder(weight_g=30000, totals=t), 'Istanbul'), 48490)
        self.assertEqual(shipping_fee(FakeOrder(weight_g=30001, totals=t), 'Istanbul'), 53480)
        self.assertEqual(shipping_fee(FakeOrder(weight_g=60000, totals=t), 'Istanbul'), 96980)

    def test_free_shipping_threshold_and_cities(self):
        'shipping is free when subtotal minus discount is at least 100000, except for Hakkari and Sirnak cities.'
        heavy = FakeOrder(weight_g=1000, totals={'subtotal': 100000, 'discount': 0})
        self.assertEqual(shipping_fee(heavy, 'Istanbul'), 0)
        below = FakeOrder(weight_g=1000, totals={'subtotal': 99999, 'discount': 0})
        self.assertEqual(shipping_fee(below, 'Istanbul'), 4990)
        net = FakeOrder(weight_g=1000, totals={'subtotal': 110000, 'discount': 10000})
        self.assertEqual(shipping_fee(net, 'Istanbul'), 0)
        self.assertEqual(shipping_fee(heavy, 'Hakkari'), 4990)
        self.assertEqual(shipping_fee(heavy, 'Şırnak'), 4990)


class AuditTests(unittest.TestCase):
    def test_entries_copies_and_fields(self):
        'entries() bir liste döndürmeli; her öğe now, order_id, old, new, actor, hash anahtarlı sözlük olmalı; dönen kopyanın değiştirilmesi günlüğü değiştirmemeli.'
        log = AuditLog()
        log.append(5, 'S000001', 'draft', 'placed', 'ops')
        e = log.entries()
        self.assertEqual(len(e), 1)
        self.assertEqual(set(e[0].keys()), {'now', 'order_id', 'old', 'new', 'actor', 'hash'})
        self.assertEqual(e[0]['now'], 5)
        self.assertEqual(e[0]['order_id'], 'S000001')
        self.assertEqual(e[0]['old'], 'draft')
        self.assertEqual(e[0]['new'], 'placed')
        self.assertEqual(e[0]['actor'], 'ops')
        e[0]['new'] = 'changed'
        self.assertEqual(log.entries()[0]['new'], 'placed')

    def test_hash_is_hex_sha256(self):
        'each record hash is a 64 character lowercase hexadecimal text, and different records have different hashes.'
        log = AuditLog()
        log.append(1, 'S000001', 'draft', 'placed', 'ops')
        log.append(2, 'S000001', 'placed', 'paid', 'ops')
        hashes = [e['hash'] for e in log.entries()]
        for h in hashes:
            self.assertEqual(len(h), 64)
            self.assertTrue(set(h) <= set('0123456789abcdef'))
        self.assertNotEqual(hashes[0], hashes[1])

    def test_verify_intact(self):
        'verify returns None for an intact chain, for the log itself and for a copy of it; an empty log is intact.'
        log = AuditLog()
        self.assertIsNone(log.verify())
        log.append(1, 'S000001', 'draft', 'placed', 'ops')
        log.append(2, 'S000001', 'placed', 'paid', 'ops')
        log.append(3, 'S000001', 'paid', 'packed', 'ops')
        self.assertIsNone(log.verify())
        self.assertIsNone(log.verify(log.entries()))

    def test_verify_detects_tampering(self):
        'verify returns the 0-based index of the first broken record in a tampered copy; the log itself stays intact.'
        log = AuditLog()
        log.append(1, 'S000001', 'draft', 'placed', 'ops')
        log.append(2, 'S000001', 'placed', 'paid', 'ops')
        log.append(3, 'S000001', 'paid', 'packed', 'ops')
        e = log.entries()
        e[2]['new'] = 'X'
        self.assertEqual(log.verify(e), 2)
        e2 = log.entries()
        e2[0]['hash'] = '0' * 64
        self.assertEqual(log.verify(e2), 0)
        self.assertIsNone(log.verify())


class ReportTests(unittest.TestCase):
    def test_top_products_delivered_only(self):
        'top_products counts quantities of delivered orders only, sorted by quantity descending, at most n.'
        orders = [
            FakeOrder(state='delivered', items=[(A, 2, 1000), (B, 5, 1)]),
            FakeOrder(state='delivered', items=[(A, 3, 1000)]),
            FakeOrder(state='paid', items=[(B, 100, 1)]),
        ]
        self.assertEqual(top_products(orders, 5), [(A, 5), (B, 5)])
        self.assertEqual(top_products(orders, 1), [(A, 5)])

    def test_top_products_ties_by_sku(self):
        'equal quantities are ordered by sku ascending.'
        orders = [FakeOrder(state='delivered', items=[(B, 5, 1), (A, 5, 1)])]
        self.assertEqual(top_products(orders, 2), [(A, 5), (B, 5)])

    def test_daily_revenue_utc3_boundary(self):
        'daily_revenue groups paid orders by day at UTC+3: 21:00 UTC belongs to the next day, 20:59:59 UTC to the same day.'
        orders = [
            FakeOrder(state='paid', paid_at=utc_ts(2024, 3, 9, 21, 0), totals={'total': 1000}),
            FakeOrder(state='paid', paid_at=utc_ts(2024, 3, 9, 20, 59, 59), totals={'total': 500}),
            FakeOrder(state='delivered', paid_at=utc_ts(2024, 3, 9, 21, 30), totals={'total': 2000}),
            FakeOrder(state='placed', paid_at=None, totals={'total': 9999}),
        ]
        self.assertEqual(daily_revenue(orders, '2024-03-10'), 3000)
        self.assertEqual(daily_revenue(orders, '2024-03-09'), 500)

    def test_daily_revenue_excludes_cancelled(self):
        'orders cancelled after payment are not counted in daily_revenue.'
        orders = [
            FakeOrder(state='paid', paid_at=utc_ts(2024, 3, 10, 6, 0), totals={'total': 700}),
            FakeOrder(state='cancelled', paid_at=utc_ts(2024, 3, 10, 6, 0), totals={'total': 300}),
        ]
        self.assertEqual(daily_revenue(orders, '2024-03-10'), 700)

    def test_low_stock_strict_threshold(self):
        'low_stock(stock, threshold, now) kullanılabilir miktarı eşikten kesin küçük olan skuları sıralı str listesi olarak döndürmeli; reserve sonrası kullanılabilir miktar düşmeli (sku CCC-0003).'
        st = Stock()
        st.receive(A, 4, 'L1', BIG)
        st.receive(B, 5, 'L1', BIG)
        st.receive('CCC-0003', 9, 'L1', BIG)
        self.assertEqual(low_stock(st, 5, 0), [A])
        st.reserve('O1', 'CCC-0003', 5, 0)
        self.assertEqual(low_stock(st, 5, 0), [A, 'CCC-0003'])


class ImportTests(unittest.TestCase):
    def test_header_must_match(self):
        'import_orders raises ValueError when the first line is not request_id;customer_id;sku;qty.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        with self.assertRaises(ValueError):
            import_orders(NL.join(['request_id;sku;qty', 'R1;AAA-0001;1']), book, 0)

    def test_rows_grouped_into_orders(self):
        'rows with the same request_id form one order, orders are numbered in file order and placed with actor import.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, unit_price=1000)
        stocked(cat, st, B, unit_price=2000)
        csv = NL.join([HDR, 'R1;C1;AAA-0001;2', 'R1;C1;BBB-0002;3', 'R2;C2;AAA-0001;1'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], ['S000001', 'S000002'])
        self.assertEqual(res['errors'], [])
        o1 = book.get('S000001')
        self.assertEqual(o1.state, 'placed')
        self.assertEqual(o1.items, [(A, 2, 1000), (B, 3, 2000)])
        self.assertEqual(log.entries()[0]['actor'], 'import')

    def test_blank_lines_counted(self):
        'blank lines are skipped but counted: a bad row after one blank line is reported at line 3.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        res = import_orders(NL.join([HDR, '', 'R1;C1;AAA-0001;x']), book, 0)
        self.assertEqual(res['created'], [])
        self.assertEqual(len(res['errors']), 1)
        self.assertEqual(res['errors'][0]['line'], 3)
        self.assertIsInstance(res['errors'][0]['reason'], str)

    def test_bad_rows_drop_only_own_order(self):
        'a bad row drops only its own order; the other orders are created and a dropped order reserves no stock.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=100)
        csv = NL.join([HDR, 'R1;C1;AAA-0001;1', 'R2;C2;AAA-0001;0', 'R3;C3;AAA-0001;1'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], ['S000001', 'S000002'])
        self.assertEqual([e['line'] for e in res['errors']], [3])
        self.assertEqual(st.available(A, 0), 98)

    def test_bad_rows_reported_lines(self):
        'unknown sku, wrong column count and retired sku rows are each reported on their own line; nothing is created for them.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        stocked(cat, st, B)
        cat.retire(B)
        csv = NL.join([HDR, 'R1;C1;ZZZ-9999;1', 'R2;C2;AAA-0001', 'R3;C3;BBB-0002;1'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], [])
        self.assertEqual([e['line'] for e in res['errors']], [2, 3, 4])

    def test_errors_in_line_order(self):
        'errors are listed in line order even when the orders are processed in another order.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        csv = NL.join([HDR, 'R1;C1;AAA-0001;1', 'R2;C2;AAA-0001;0', 'R1;C1;AAA-0001;x'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], [])
        self.assertEqual([e['line'] for e in res['errors']], [3, 4])

    def test_insufficient_stock_first_line(self):
        'when stock is insufficient for an order its first line is reported as the error and the order is not created.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=3)
        csv = NL.join([HDR, 'R1;C1;AAA-0001;2', 'R1;C1;AAA-0001;2'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], [])
        self.assertEqual([e['line'] for e in res['errors']], [2])

    def test_dropped_order_consumes_no_number(self):
        'an order dropped by the import gets no order number; the next created order takes the next number.'
        cat, st, log, book = new_book()
        stocked(cat, st, A, qty=3)
        csv = NL.join([HDR, 'R1;C1;AAA-0001;2', 'R1;C1;AAA-0001;2', 'R2;C2;AAA-0001;1'])
        res = import_orders(csv, book, 0)
        self.assertEqual(res['created'], ['S000001'])

    def test_more_than_5000_rows_rejected(self):
        'more than 5000 data rows raises ValueError before anything is processed.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        rows = [HDR] + ['R%d;C1;AAA-0001;1' % i for i in range(5001)]
        with self.assertRaises(ValueError):
            import_orders(NL.join(rows), book, 0)
        self.assertEqual(book.create(Customer('C9')).id, 'S000001')

    def test_5000_rows_accepted(self):
        'exactly 5000 data rows are accepted and the call returns the created and errors keys.'
        cat, st, log, book = new_book()
        stocked(cat, st, A)
        rows = [HDR] + ['R0;C1;AAA-0001;1'] * 5000
        res = import_orders(NL.join(rows), book, 0)
        self.assertEqual(set(res.keys()), {'created', 'errors'})


if __name__ == '__main__':
    unittest.main()
