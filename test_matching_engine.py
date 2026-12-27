import unittest
from matching_engine import MatchingEngine


class LimitOrderTests(unittest.TestCase):
    def test_buy_limit_rests_when_no_seller(self):
        '''Karşılıksız alış limit emri alış tarafında fiyat ve miktarıyla dinlenir, remaining miktarı verir ve işlem oluşmaz.'''
        e = MatchingEngine()
        oid = e.submit_limit('buy', 10, 5)
        self.assertEqual(e.book(), {'bids': [(10, 5)], 'asks': []})
        self.assertEqual(e.remaining(oid), 5)
        self.assertEqual(e.trades(), [])

    def test_sell_limit_rests_when_no_buyer(self):
        '''Karşılıksız satış limit emri satış tarafında fiyat ve miktarıyla dinlenir.'''
        e = MatchingEngine()
        e.submit_limit('sell', 12, 4)
        self.assertEqual(e.book(), {'bids': [], 'asks': [(12, 4)]})
        self.assertEqual(e.trades(), [])

    def test_crossing_limit_fills_fully_at_resting_price(self):
        '''Uygun fiyatlı limit emir karşı emirle tam eşleşir; işlem dinlenen emrin fiyatından oluşur ve iki emrin remaining değeri 0 olur.'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 5)
        b = e.submit_limit('buy', 12, 5)
        self.assertEqual(e.trades(), [(10, 5, b, s)])
        self.assertEqual(e.remaining(b), 0)
        self.assertEqual(e.remaining(s), 0)
        self.assertEqual(e.book(), {'bids': [], 'asks': []})

    def test_remaining_of_fully_executed_resting_order_is_zero(self):
        '''Dinlenen satış emri karşı alışla tamamen tüketildiğinde remaining değeri 0 olur.'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 3)
        e.submit_market('buy', 3)
        self.assertEqual(e.remaining(s), 0)

    def test_incoming_buy_partially_filled_rest_rests(self):
        '''Gelen alış emri daha az satış miktarıyla kısmi gerçekleşir; kalan miktar alış defterinde dinlenir ve remaining onu gösterir.'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 3)
        b = e.submit_limit('buy', 10, 5)
        self.assertEqual(e.trades(), [(10, 3, b, s)])
        self.assertEqual(e.remaining(b), 2)
        self.assertEqual(e.book(), {'bids': [(10, 2)], 'asks': []})

    def test_resting_sell_partially_filled(self):
        '''Dinlenen satış emri kısmen gerçekleşir; kalan miktar satış defterinde kalır ve remaining kalan miktarı verir.'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 5)
        b = e.submit_limit('buy', 10, 2)
        self.assertEqual(e.trades(), [(10, 2, b, s)])
        self.assertEqual(e.remaining(s), 3)
        self.assertEqual(e.remaining(b), 0)
        self.assertEqual(e.book(), {'bids': [], 'asks': [(10, 3)]})

    def test_buy_meets_lowest_ask_first(self):
        '''Alış emri en düşük fiyatlı satışı önce eşleştirir; işlem o satış emrinin fiyatından oluşur.'''
        e = MatchingEngine()
        a = e.submit_limit('sell', 11, 5)
        b = e.submit_limit('sell', 10, 5)
        x = e.submit_limit('buy', 12, 5)
        self.assertEqual(e.trades(), [(10, 5, x, b)])
        self.assertEqual(e.remaining(a), 5)
        self.assertEqual(e.remaining(b), 0)

    def test_sell_meets_highest_bid_first(self):
        '''Satış emri en yüksek fiyatlı alışı önce eşleştirir; işlem dinlenen alış emrinin fiyatından oluşur.'''
        e = MatchingEngine()
        a = e.submit_limit('buy', 9, 5)
        b = e.submit_limit('buy', 10, 5)
        x = e.submit_limit('sell', 8, 5)
        self.assertEqual(e.trades(), [(10, 5, b, x)])
        self.assertEqual(e.remaining(a), 5)

    def test_non_crossing_limits_do_not_match(self):
        '''Fiyatı uymayan limit emirler eşleşmez; her biri kendi tarafında dinlenir.'''
        e = MatchingEngine()
        e.submit_limit('sell', 11, 5)
        e.submit_limit('buy', 10, 5)
        self.assertEqual(e.trades(), [])
        self.assertEqual(e.book(), {'bids': [(10, 5)], 'asks': [(11, 5)]})

    def test_time_priority_for_sells(self):
        '''Aynı fiyattaki satış emirlerinde önce gönderilen emir önce eşleşir.'''
        e = MatchingEngine()
        a = e.submit_limit('sell', 10, 5)
        b = e.submit_limit('sell', 10, 5)
        x = e.submit_limit('buy', 10, 3)
        self.assertEqual(e.trades(), [(10, 3, x, a)])
        self.assertEqual(e.remaining(a), 2)
        self.assertEqual(e.remaining(b), 5)

    def test_time_priority_for_buys(self):
        '''Aynı fiyattaki alış emirlerinde önce gönderilen emir önce eşleşir.'''
        e = MatchingEngine()
        a = e.submit_limit('buy', 10, 5)
        b = e.submit_limit('buy', 10, 5)
        x = e.submit_limit('sell', 10, 3)
        self.assertEqual(e.trades(), [(10, 3, a, x)])
        self.assertEqual(e.remaining(b), 5)

    def test_limit_sell_walks_bid_levels_without_going_below_limit(self):
        '''Satış limit emri en yüksek alıştan başlayarak birden çok seviyeyi tüketir ve limit fiyatının altındaki alışla eşleşmez.'''
        e = MatchingEngine()
        a = e.submit_limit('buy', 10, 2)
        b = e.submit_limit('buy', 9, 3)
        x = e.submit_limit('sell', 9, 4)
        self.assertEqual(e.trades(), [(10, 2, a, x), (9, 2, b, x)])
        self.assertEqual(e.remaining(x), 0)
        self.assertEqual(e.book(), {'bids': [(9, 1)], 'asks': []})

    def test_limit_price_equal_to_opposite_price_executes(self):
        '''Alış fiyatı satış fiyatına eşitse limit emir eşleşir (sınır değer).'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 5)
        b = e.submit_limit('buy', 10, 5)
        self.assertEqual(e.trades(), [(10, 5, b, s)])


class MarketOrderTests(unittest.TestCase):
    def test_market_buy_walks_ask_levels(self):
        '''Piyasa alış emri en düşük satıştan başlayarak birden çok seviyeyi tüketir; defterde dinlenmez.'''
        e = MatchingEngine()
        a = e.submit_limit('sell', 10, 2)
        b = e.submit_limit('sell', 11, 3)
        m = e.submit_market('buy', 4)
        self.assertEqual(e.trades(), [(10, 2, m, a), (11, 2, m, b)])
        self.assertEqual(e.remaining(b), 1)
        self.assertEqual(e.book(), {'bids': [], 'asks': [(11, 1)]})

    def test_market_sell_walks_bid_levels(self):
        '''Piyasa satış emri en yüksek alıştan başlayarak eşleşir.'''
        e = MatchingEngine()
        a = e.submit_limit('buy', 10, 2)
        b = e.submit_limit('buy', 9, 5)
        m = e.submit_market('sell', 3)
        self.assertEqual(e.trades(), [(10, 2, a, m), (9, 1, b, m)])
        self.assertEqual(e.remaining(b), 4)

    def test_market_remainder_is_discarded(self):
        '''Piyasa emrinin karşı tarafta yetmeyen kısmı iptal edilir ve defterde dinlenmez: sonradan gelen satış emri bu kısımla eşleşmez.'''
        e = MatchingEngine()
        e.submit_limit('sell', 10, 3)
        e.submit_market('buy', 5)
        self.assertEqual(e.trades(), [(10, 3, 2, 1)])
        self.assertEqual(e.book(), {'bids': [], 'asks': []})
        e.submit_limit('sell', 10, 2)
        self.assertEqual(len(e.trades()), 1)
        self.assertEqual(e.book(), {'bids': [], 'asks': [(10, 2)]})

    def test_market_order_on_empty_book_does_nothing(self):
        '''Karşı taraf boşken piyasa emri işlem oluşturmaz ve defterde dinlenmez.'''
        e = MatchingEngine()
        e.submit_market('buy', 3)
        self.assertEqual(e.trades(), [])
        self.assertEqual(e.book(), {'bids': [], 'asks': []})


class CancelTests(unittest.TestCase):
    def test_cancel_open_order_removes_it(self):
        '''Açık emir iptal edilir: cancel True döner, emir defterden kalkar ve sonradan gelen karşı emirle eşleşmez.'''
        e = MatchingEngine()
        b = e.submit_limit('buy', 10, 5)
        self.assertTrue(e.cancel(b))
        self.assertEqual(e.book(), {'bids': [], 'asks': []})
        e.submit_limit('sell', 10, 5)
        self.assertEqual(e.trades(), [])

    def test_cancel_partially_filled_order_removes_remainder(self):
        '''Kısmen gerçekleşmiş açık emir iptal edilebilir; yalnızca kalan miktar defterden kalkar ve sonraki alış yalnızca eski işlemle kalır.'''
        e = MatchingEngine()
        s = e.submit_limit('sell', 10, 5)
        e.submit_limit('buy', 10, 2)
        self.assertTrue(e.cancel(s))
        self.assertEqual(e.book(), {'bids': [], 'asks': []})
        e.submit_limit('buy', 10, 3)
        self.assertEqual(len(e.trades()), 1)


class BookAndTradesTests(unittest.TestCase):
    def test_bid_book_aggregates_levels_descending(self):
        '''Alış defteri aynı fiyattaki miktarları toplar ve fiyatı yüksekten düşüğe sıralar; her seviye (fiyat, toplam miktar) olarak verilir.'''
        e = MatchingEngine()
        e.submit_limit('buy', 10, 2)
        e.submit_limit('buy', 10, 3)
        e.submit_limit('buy', 9, 4)
        self.assertEqual(e.book(), {'bids': [(10, 5), (9, 4)], 'asks': []})

    def test_ask_book_sorted_ascending(self):
        '''Satış defteri fiyatı düşükten yükseğe sıralar.'''
        e = MatchingEngine()
        e.submit_limit('sell', 12, 1)
        e.submit_limit('sell', 10, 2)
        e.submit_limit('sell', 11, 3)
        self.assertEqual(e.book(), {'bids': [], 'asks': [(10, 2), (11, 3), (12, 1)]})

    def test_empty_engine_state(self):
        '''Yeni motorun defteri bids ve asks boş listeler; işlem listesi boştur.'''
        e = MatchingEngine()
        self.assertEqual(e.book(), {'bids': [], 'asks': []})
        self.assertEqual(e.trades(), [])

    def test_trades_in_execution_order(self):
        '''İşlemler gerçekleşme sırasıyla listelenir; her biri (fiyat, miktar, alış emri id, satış emri id) tuple'ıdır.'''
        e = MatchingEngine()
        a = e.submit_limit('sell', 10, 1)
        b = e.submit_limit('sell', 11, 1)
        x = e.submit_limit('buy', 12, 1)
        y = e.submit_limit('buy', 12, 1)
        self.assertEqual(e.trades(), [(10, 1, x, a), (11, 1, y, b)])

    def test_incoming_sell_id_recorded_as_sell_id(self):
        '''Gelen satış emri eşleştiğinde işlem kaydında satış emri id'si gelen emrin id'sidir.'''
        e = MatchingEngine()
        b = e.submit_limit('buy', 10, 4)
        x = e.submit_limit('sell', 9, 4)
        self.assertEqual(e.trades(), [(10, 4, b, x)])

    def test_submit_returns_distinct_int_ids(self):
        '''Gönderim metodları her emir için farklı bir int id döndürür.'''
        e = MatchingEngine()
        ids = [e.submit_limit('buy', 10, 1), e.submit_market('sell', 1), e.submit_limit('sell', 20, 1)]
        for oid in ids:
            self.assertIsInstance(oid, int)
        self.assertEqual(len(set(ids)), 3)


if __name__ == '__main__':
    unittest.main()
