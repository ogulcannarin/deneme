import unittest
from dry_cleaning_shop import Shop

PRICES = {'shirt': (10, 2), 'suit': (30, 4), 'dress': (20, 3)}


def make_shop(capacity=50, fee=50):
    return Shop(daily_capacity=capacity, prices=PRICES, urgent_fee_percent=fee)


class PricingTests(unittest.TestCase):
    def test_order_price_is_sum_of_garment_prices(self):
        'Siparis fiyati kiyafetlerin fiyatlarinin toplamidir: shirt 10 + suit 30 = 40.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'suit'], 0)
        self.assertEqual(order.price, 40)

    def test_repeated_garment_counts_each(self):
        'Ayni kiyafet tekrar edildiginde her biri ayri ayri fiyatlanir: 10 + 10 + 20 = 40.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'shirt', 'dress'], 0)
        self.assertEqual(order.price, 40)

    def test_unknown_garment_type_raises_keyerror(self):
        'Fiyat listesinde olmayan bir kiyafet turu KeyError verir.'
        shop = make_shop(capacity=50, fee=50)
        with self.assertRaises(KeyError):
            shop.accept_order('Ali', ['hat'], 0)

    def test_negative_price_rejected(self):
        'Negatif bir kiyafet fiyati ile Shop olusturulamaz: ValueError.'
        with self.assertRaises(ValueError):
            Shop(daily_capacity=10, prices={'shirt': (-1, 2)}, urgent_fee_percent=0)

    def test_zero_price_accepted(self):
        'Fiyati 0 olan kiyafet kabul edilir ve siparis fiyati 0 olur.'
        shop = Shop(daily_capacity=10, prices={'free': (0, 1)}, urgent_fee_percent=0)
        order = shop.accept_order('Ali', ['free'], 0)
        self.assertEqual(order.price, 0)


class DeliveryTests(unittest.TestCase):
    def test_delivery_day_uses_longest_turnaround(self):
        'Teslim gunu, siparisteki kiyafetlerin en uzun sure gunu kadar sonra olur: 5 + max(2, 4) = 9.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'suit'], 5)
        self.assertEqual(order.delivery_day, 9)

    def test_single_garment_delivery_uses_its_turnaround(self):
        'Tek kiyafetli siparisin teslim gunu, o turun sure gunu kadar sonradir: 5 + 2 = 7.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt'], 5)
        self.assertEqual(order.delivery_day, 7)


class CapacityTests(unittest.TestCase):
    def test_negative_capacity_rejected(self):
        'Negatif gunluk kapasite ile Shop olusturulamaz: ValueError.'
        with self.assertRaises(ValueError):
            Shop(daily_capacity=-1, prices=PRICES, urgent_fee_percent=0)

    def test_zero_capacity_is_allowed_but_takes_no_garment(self):
        'Kapasite 0 kabul edilir; o kapasiteye bir kiyafet bile sigmaz: ValueError.'
        shop = Shop(daily_capacity=0, prices=PRICES, urgent_fee_percent=0)
        with self.assertRaises(ValueError):
            shop.accept_order('Ali', ['shirt'], 0)

    def test_order_filling_exact_capacity_accepted(self):
        'Bir gunun kapasitesi tam dolacak siparis kabul edilir (3 kiyafet, kapasite 3).'
        shop = make_shop(capacity=3, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'shirt', 'shirt'], 0)
        self.assertEqual(order.delivery_day, 2)
        self.assertEqual(shop.daily_report(2)['orders'], 1)

    def test_order_exceeding_capacity_raises_valueerror(self):
        'Teslim gununun kapasitesini asan siparis ValueError verir (2 + 2 > 3).'
        shop = make_shop(capacity=3, fee=50)
        shop.accept_order('Ali', ['shirt', 'shirt'], 0)
        with self.assertRaises(ValueError):
            shop.accept_order('Veli', ['shirt', 'shirt'], 0)

    def test_rejected_order_is_not_recorded(self):
        'Kapasite asildiginda reddedilen siparis kayda gecmez: rapordaki siparis sayisi 1 kalir.'
        shop = make_shop(capacity=3, fee=50)
        shop.accept_order('Ali', ['shirt', 'shirt'], 0)
        with self.assertRaises(ValueError):
            shop.accept_order('Veli', ['shirt', 'shirt'], 0)
        self.assertEqual(shop.daily_report(2)['orders'], 1)

    def test_capacity_is_counted_per_delivery_day(self):
        'Kapasite teslim gunu bazinda sayilir: dolu gune kabul edilmeyen siparis, ertesi teslim gunune kabul edilir.'
        shop = make_shop(capacity=2, fee=50)
        shop.accept_order('Ali', ['shirt', 'shirt'], 0)
        order = shop.accept_order('Veli', ['shirt'], 1)
        self.assertEqual(order.delivery_day, 3)


class UrgentTests(unittest.TestCase):
    def test_urgent_fee_added_as_percentage(self):
        'Acil siparisin fiyatina yuzde ucret eklenir: 40 + %50 = 60.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'suit'], 0, urgent=True)
        self.assertAlmostEqual(order.price, 60.0)

    def test_regular_order_has_no_fee(self):
        'Acil olmayan siparise ucret eklenmez: fiyat 40 kalir (fee 50).'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt', 'suit'], 0, urgent=False)
        self.assertEqual(order.price, 40)

    def test_urgent_order_delivered_on_placed_day(self):
        'Acil siparis en erken gune, yani verildigi gune teslim edilir: teslim gunu 4.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['suit'], 4, urgent=True)
        self.assertEqual(order.delivery_day, 4)

    def test_urgent_fits_without_moving(self):
        'Acil siparis sigarsa mevcut siparisler tasinmaz: 10 siparis teslim gununde kalir.'
        shop = make_shop(capacity=50, fee=50)
        regular = []
        for _ in range(10):
            regular.append(shop.accept_order('Ali', ['shirt'], 0))
        urgent = shop.accept_order('Veli', ['shirt'] * 5, 2, urgent=True)
        self.assertEqual(urgent.delivery_day, 2)
        self.assertEqual([o.delivery_day for o in regular], [2] * 10)

    def test_urgent_moves_most_recent_regular_orders(self):
        'Kapasite dolunca en son eklenen normal siparisler sonraki gune tasinir: 45 + 10 > 50 ise son 5 siparis gun 3e gider.'
        shop = make_shop(capacity=50, fee=50)
        regular = []
        for _ in range(45):
            regular.append(shop.accept_order('Ali', ['shirt'], 0))
        urgent = shop.accept_order('Veli', ['shirt'] * 10, 2, urgent=True)
        self.assertEqual(urgent.delivery_day, 2)
        self.assertEqual([o.delivery_day for o in regular[:40]], [2] * 40)
        self.assertEqual([o.delivery_day for o in regular[40:]], [3] * 5)

    def test_moved_orders_keep_price(self):
        'Tasinan siparislerin fiyati degismez: her biri 10 olarak kalir.'
        shop = make_shop(capacity=50, fee=50)
        regular = []
        for _ in range(45):
            regular.append(shop.accept_order('Ali', ['shirt'], 0))
        shop.accept_order('Veli', ['shirt'] * 10, 2, urgent=True)
        self.assertEqual(regular[44].price, 10)

    def test_urgent_skips_full_day_when_moving(self):
        'Tasinan siparis dolu gunu atlar ve ilk yer olan gune gider; hicbir gun kapasiteyi asmaz.'
        shop = make_shop(capacity=2, fee=50)
        shop.accept_order('Ali', ['shirt'], 0)
        second = shop.accept_order('Ali', ['shirt'], 0)
        shop.accept_order('Veli', ['shirt'], 1)
        shop.accept_order('Veli', ['shirt'], 1)
        urgent = shop.accept_order('Ana', ['shirt'], 2, urgent=True)
        self.assertEqual(urgent.delivery_day, 2)
        self.assertEqual(second.delivery_day, 4)

    def test_urgent_larger_than_capacity_raises(self):
        'Kapasitesinden buyuk acil siparis, hicbir siparis tasinsa da sigmaz: ValueError (4 > 3).'
        shop = make_shop(capacity=3, fee=50)
        with self.assertRaises(ValueError):
            shop.accept_order('Ali', ['shirt'] * 4, 0, urgent=True)


class CollectionTests(unittest.TestCase):
    def test_collect_marks_order_collected(self):
        'collect siparisi teslim alindi olarak isaretler ve siparisi dondurur.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt'], 0)
        result = shop.collect(order.id)
        self.assertTrue(result.collected)
        self.assertEqual(result.id, order.id)

    def test_collect_unknown_id_raises_keyerror(self):
        'Bilinmeyen siparis numarasi icin collect KeyError verir.'
        shop = make_shop(capacity=50, fee=50)
        with self.assertRaises(KeyError):
            shop.collect(999)

    def test_unclaimed_after_delivery_passed_and_days(self):
        'Teslim tarihi gectikten ve uzerinden 3 gun gectikten sonra alinmamis siparis sahiplenilmemis sayilir (teslim 2, bugun 5).'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt'], 0)
        result = shop.unclaimed(5, 3)
        self.assertEqual([o.id for o in result], [order.id])

    def test_unclaimed_not_yet_enough_days(self):
        'Teslimden beri gun sayisi istenen sayiya ulasmamissa siparis sahiplenilmemis sayilmaz (teslim 2, bugun 4, 3 gun).'
        shop = make_shop(capacity=50, fee=50)
        shop.accept_order('Ali', ['shirt'], 0)
        self.assertEqual(shop.unclaimed(4, 3), [])

    def test_unclaimed_excludes_collected(self):
        'Teslim alinmis siparis sahiplenilmemis listesine girmez.'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt'], 0)
        shop.collect(order.id)
        self.assertEqual(shop.unclaimed(10, 1), [])

    def test_unclaimed_not_counted_on_delivery_day(self):
        'Teslim gunu henuz gecmemisse, gun sayisi 0 olsa bile siparis sahiplenilmemis sayilmaz (teslim 2, bugun 2).'
        shop = make_shop(capacity=50, fee=50)
        shop.accept_order('Ali', ['shirt'], 0)
        self.assertEqual(shop.unclaimed(2, 0), [])

    def test_zero_days_counts_from_day_after_delivery(self):
        'Gun sayisi 0 iken teslimden bir gun sonra siparis sahiplenilmemis sayilir, ama 1 gun sayisi da tam sinirdir (teslim 2, bugun 3).'
        shop = make_shop(capacity=50, fee=50)
        order = shop.accept_order('Ali', ['shirt'], 0)
        self.assertEqual([o.id for o in shop.unclaimed(3, 0)], [order.id])
        self.assertEqual([o.id for o in shop.unclaimed(3, 1)], [order.id])


class ReportTests(unittest.TestCase):
    def test_daily_report_earnings_and_count(self):
        'Gunluk rapor, o gune teslim edilen siparislerin toplam kazancini (earnings) ve sayisini (orders) verir: 10 + 10 = 20, 2 siparis.'
        shop = make_shop(capacity=50, fee=50)
        shop.accept_order('Ali', ['shirt'], 0)
        shop.accept_order('Veli', ['shirt'], 0)
        report = shop.daily_report(2)
        self.assertEqual(report['earnings'], 20)
        self.assertEqual(report['orders'], 2)

    def test_daily_report_includes_urgent_fee(self):
        "daily_report(day) returns a dict with key 'earnings' (float; the order price plus the urgent percentage fee on urgent orders) and key 'orders' (count of orders delivered that day)."
        shop = make_shop(capacity=50, fee=50)
        shop.accept_order('Ali', ['shirt'], 2, urgent=True)
        report = shop.daily_report(2)
        self.assertAlmostEqual(report['earnings'], 15.0)
        self.assertEqual(report['orders'], 1)

    def test_daily_report_empty_day(self):
        'Siparis olmayan bir gun icin rapor earnings 0 ve orders 0 verir.'
        shop = make_shop(capacity=50, fee=50)
        report = shop.daily_report(9)
        self.assertEqual(report['earnings'], 0)
        self.assertEqual(report['orders'], 0)

    def test_report_follows_moved_orders(self):
        'Rapor siparisin guncel teslim gunune gore hesaplanir: tasinan siparis gun 4 raporunda gorunur (10).'
        shop = make_shop(capacity=2, fee=50)
        shop.accept_order('Ali', ['shirt'], 0)
        shop.accept_order('Ali', ['shirt'], 0)
        shop.accept_order('Veli', ['shirt'], 1)
        shop.accept_order('Veli', ['shirt'], 1)
        shop.accept_order('Ana', ['shirt'], 2, urgent=True)
        report = shop.daily_report(4)
        self.assertEqual(report['orders'], 1)
        self.assertEqual(report['earnings'], 10)


if __name__ == '__main__':
    unittest.main()
