import unittest

from fifo_lots import Lot, LotQueue
from fifo_stock_ledger import StockLedger


def queue_with(*pairs):
    q = LotQueue()
    for qty, cost in pairs:
        q.add(Lot(qty, cost))
    return q


def rep(ledger, sku):
    return ledger.report()[sku]


class TestLot(unittest.TestCase):
    def test_lot_exposes_qty_and_unit_cost(self):
        'Lot(3, 100) nesnesi qty=3 ve unit_cost=100 değerlerini okunabilir öznitelik olarak verir.'
        lot = Lot(3, 100)
        self.assertEqual(lot.qty, 3)
        self.assertEqual(lot.unit_cost, 100)

    def test_lot_zero_unit_cost_accepted(self):
        'unit_cost 0 kabul edilir; Lot(1, 0).unit_cost değeri 0 olur.'
        self.assertEqual(Lot(1, 0).unit_cost, 0)

    def test_lot_zero_qty_rejected(self):
        'qty 0 olduğunda Lot ValueError fırlatır.'
        with self.assertRaises(ValueError):
            Lot(0, 100)

    def test_lot_negative_qty_rejected(self):
        'qty -1 olduğunda Lot ValueError fırlatır.'
        with self.assertRaises(ValueError):
            Lot(-1, 100)

    def test_lot_negative_unit_cost_rejected(self):
        'unit_cost -1 olduğunda Lot ValueError fırlatır.'
        with self.assertRaises(ValueError):
            Lot(1, -1)


class TestLotQueue(unittest.TestCase):
    def test_add_appends_at_end(self):
        'add sona ekler; lots() önce eklenen (2, 100) sonra (3, 130) döndürür.'
        q = LotQueue()
        q.add(Lot(2, 100))
        q.add(Lot(3, 130))
        self.assertEqual(q.lots(), [(2, 100), (3, 130)])

    def test_take_lots_fifo_splits_oldest(self):
        'take_lots(12) on (10,100),(5,130) en eskiden başlar: [(10,100),(2,130)] döner, kalan [(3,130)] olur.'
        q = queue_with((10, 100), (5, 130))
        parts = q.take_lots(12)
        self.assertEqual([(p.qty, p.unit_cost) for p in parts], [(10, 100), (2, 130)])
        self.assertEqual(q.lots(), [(3, 130)])

    def test_take_lots_returns_lot_objects(self):
        'take_lots sonucu Lot nesneleri listesidir; kısmi çıkışta parça qty=3, unit_cost=100 olan bir Lot olur.'
        parts = queue_with((10, 100), (5, 130)).take_lots(3)
        self.assertEqual(len(parts), 1)
        self.assertIsInstance(parts[0], Lot)
        self.assertEqual(parts[0].qty, 3)
        self.assertEqual(parts[0].unit_cost, 100)

    def test_take_lots_exact_first_lot(self):
        'LotQueue.take_lots(qty) returns a list of Lot objects (attributes qty, unit_cost) oldest first; take_lots(10) on (10,100),(5,130) gives [(10,100)] and lots() becomes [(5,130)].'
        q = queue_with((10, 100), (5, 130))
        parts = q.take_lots(10)
        self.assertEqual([(p.qty, p.unit_cost) for p in parts], [(10, 100)])
        self.assertEqual(q.lots(), [(5, 130)])

    def test_take_lots_entire_stock_allowed(self):
        'Eldeki tüm adet (15) take_lots ile çıkarılabilir; sonra available() 0 olur.'
        q = queue_with((10, 100), (5, 130))
        q.take_lots(15)
        self.assertEqual(q.available(), 0)

    def test_take_lots_zero_rejected_unchanged(self):
        'take_lots(0) ValueError fırlatır ve kuyruk değişmez.'
        q = queue_with((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take_lots(0)
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_lots_negative_rejected_unchanged(self):
        'take_lots(-1) ValueError fırlatır ve kuyruk değişmez.'
        q = queue_with((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take_lots(-1)
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_lots_over_available_rejected_unchanged(self):
        'take_lots(16), eldeki 15 adetten fazla olduğu için ValueError fırlatır ve kuyruk değişmez.'
        q = queue_with((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take_lots(16)
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_returns_total_cost(self):
        'take(12) FIFO ile 1260 (10*100+2*130) döndürür ve kalan [(3,130)] olur.'
        q = queue_with((10, 100), (5, 130))
        self.assertEqual(q.take(12), 1260)
        self.assertEqual(q.lots(), [(3, 130)])

    def test_take_over_available_rejected_unchanged(self):
        'take(16) ValueError fırlatır ve kalan adet 15 olarak değişmeden kalır.'
        q = queue_with((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take(16)
        self.assertEqual(q.available(), 15)

    def test_available_counts_units(self):
        'available() kalan adedi verir: 15, take(12) sonrası 3.'
        q = queue_with((10, 100), (5, 130))
        self.assertEqual(q.available(), 15)
        q.take(12)
        self.assertEqual(q.available(), 3)

    def test_value_sums_cost(self):
        'value() kalan birimlerin toplam maliyetini verir: 1650, take(12) sonrası 390.'
        q = queue_with((10, 100), (5, 130))
        self.assertEqual(q.value(), 1650)
        q.take(12)
        self.assertEqual(q.value(), 390)

    def test_empty_queue_zero(self):
        'Boş kuyrukta available() 0, value() 0 ve lots() boş liste döner.'
        q = LotQueue()
        self.assertEqual(q.available(), 0)
        self.assertEqual(q.value(), 0)
        self.assertEqual(q.lots(), [])

    def test_lots_lists_remaining_oldest_first(self):
        'take(1) sonrası lots() kalan çiftleri en eskiden yeniye verir: [(1,50),(4,70),(1,90)].'
        q = queue_with((2, 50), (4, 70), (1, 90))
        q.take(1)
        self.assertEqual(q.lots(), [(1, 50), (4, 70), (1, 90)])


class TestStockLedger(unittest.TestCase):
    def test_receive_registers_sku_in_report(self):
        'receive(a, 5, 100) sonrası report()[a] tam olarak on_hand 5, value 500, cogs 0, loss 0 olur.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_sku_queues_are_separate(self):
        'Her sku ayrı kuyruk kullanır: a için ship b stokunu etkilemez; b on_hand 3, value 600 kalır.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.receive('b', 3, 200)
        self.assertEqual(ledger.ship('a', 5), 500)
        self.assertEqual(rep(ledger, 'b')['on_hand'], 3)
        self.assertEqual(rep(ledger, 'b')['value'], 600)

    def test_ship_example_cost_and_remaining(self):
        'Örnek: 10@100 ve 5@130 alınıp 12 satılınca maliyet 1260, kalan on_hand 3, value 390, cogs 1260 olur.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        ledger.receive('a', 5, 130)
        self.assertEqual(ledger.ship('a', 12), 1260)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 3, 'value': 390, 'cogs': 1260, 'loss': 0})

    def test_ship_accumulates_cogs(self):
        'Birden çok ship cogs toplamına eklenir: 10@100 iken 2 ve 3 satışı cogs 500 yapar, on_hand 5 kalır.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        self.assertEqual(ledger.ship('a', 2), 200)
        self.assertEqual(ledger.ship('a', 3), 300)
        self.assertEqual(rep(ledger, 'a')['cogs'], 500)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 5)

    def test_ship_entire_stock_allowed(self):
        'Eldeki tüm adet satılabilir: 5@100 iken ship(a, 5) 500 döner, on_hand 0 ve value 0 olur.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        self.assertEqual(ledger.ship('a', 5), 500)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 0)
        self.assertEqual(rep(ledger, 'a')['value'], 0)

    def test_ship_insufficient_rejected_nothing_changes(self):
        'Yetersiz stokta ship(a, 11) ValueError fırlatır; 10@100 stoku, cogs 0 olarak aynen kalır.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        with self.assertRaises(ValueError):
            ledger.ship('a', 11)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 10, 'value': 1000, 'cogs': 0, 'loss': 0})

    def test_ship_unknown_sku_keyerror(self):
        'Defterde hiç olmayan sku için ship KeyError fırlatır.'
        ledger = StockLedger()
        ledger.receive('b', 1, 1)
        with self.assertRaises(KeyError):
            ledger.ship('a', 1)

    def test_ship_sku_with_no_stock_valueerror(self):
        'Defterde geçmiş ama stoku biten sku için ship ValueError fırlatır (KeyError değil).'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.ship('a', 5)
        with self.assertRaises(ValueError):
            ledger.ship('a', 1)

    def test_adjust_negative_adds_loss(self):
        'adjust(a, -12) FIFO ile 12 adet çıkarır: loss 1260 olur, on_hand 3, value 390, cogs 0.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        ledger.receive('a', 5, 130)
        ledger.adjust('a', -12)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 3, 'value': 390, 'cogs': 0, 'loss': 1260})

    def test_adjust_negative_entire_stock_allowed(self):
        'adjust(a, -5), 5@100 stokun tamamını çıkarır: loss 500, on_hand 0.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.adjust('a', -5)
        self.assertEqual(rep(ledger, 'a')['loss'], 500)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 0)

    def test_adjust_negative_insufficient_rejected(self):
        'adjust(a, -6), 5 adet stokla ValueError fırlatır ve on_hand 5, loss 0 aynen kalır.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        with self.assertRaises(ValueError):
            ledger.adjust('a', -6)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_adjust_positive_adds_units_at_unit_cost(self):
        'adjust(a, 3), tek parti 5@100 iken 3 adet 100 birim maliyetle eklenir: on_hand 8, value 800.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.adjust('a', 3)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 8)
        self.assertEqual(rep(ledger, 'a')['value'], 800)

    def test_adjust_positive_uses_tail_unit_cost(self):
        'adjust(a, 4) elde olan son partinin (130) birim maliyetini kullanır; 10@100, 5@130, 3 satış sonrası value 1870 olur.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        ledger.receive('a', 5, 130)
        ledger.ship('a', 3)
        ledger.adjust('a', 4)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 16)
        self.assertEqual(rep(ledger, 'a')['value'], 1870)

    def test_adjust_positive_without_stock_valueerror(self):
        'Elde hiç parti yokken (kuyruk boş) adjust(a, 2) ValueError fırlatır ve on_hand 0 kalır.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.ship('a', 5)
        with self.assertRaises(ValueError):
            ledger.adjust('a', 2)
        self.assertEqual(rep(ledger, 'a')['on_hand'], 0)

    def test_adjust_zero_rejected(self):
        'adjust(a, 0) ValueError fırlatır ve rapor değişmez (on_hand 5, loss 0).'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        with self.assertRaises(ValueError):
            ledger.adjust('a', 0)
        self.assertEqual(rep(ledger, 'a'), {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_adjust_unknown_sku_keyerror(self):
        'Defterde hiç olmayan sku için adjust KeyError fırlatır.'
        ledger = StockLedger()
        ledger.receive('b', 1, 1)
        with self.assertRaises(KeyError):
            ledger.adjust('a', 1)

    def test_transfer_moves_parts_with_costs(self):
        'transfer_to, 12 adedi birim maliyetleriyle taşır: kaynak on_hand 3 value 390; hedef on_hand 14 value 1360.'
        src = StockLedger()
        dst = StockLedger()
        src.receive('a', 10, 100)
        src.receive('a', 5, 130)
        dst.receive('a', 2, 50)
        src.transfer_to(dst, 'a', 12)
        self.assertEqual(rep(src, 'a')['on_hand'], 3)
        self.assertEqual(rep(src, 'a')['value'], 390)
        self.assertEqual(rep(dst, 'a')['on_hand'], 14)
        self.assertEqual(rep(dst, 'a')['value'], 1360)

    def test_transfer_keeps_order_at_end(self):
        'Taşınan parçalar hedef kuyruğun sonuna eklenir: hedefte önce (2,50) sonra (3,100) olur; ilk satış 100 döner.'
        src = StockLedger()
        dst = StockLedger()
        dst.receive('a', 2, 50)
        src.receive('a', 10, 100)
        src.transfer_to(dst, 'a', 3)
        self.assertEqual(dst.ship('a', 2), 100)
        self.assertEqual(rep(dst, 'a')['on_hand'], 3)
        self.assertEqual(rep(dst, 'a')['value'], 300)

    def test_transfer_not_counted_in_cogs_loss(self):
        'transfer_to cogs ve loss toplamlarını değiştirmez; her iki defterde cogs 0 ve loss 0 kalır.'
        src = StockLedger()
        dst = StockLedger()
        src.receive('a', 10, 100)
        src.transfer_to(dst, 'a', 4)
        self.assertEqual(rep(src, 'a')['cogs'], 0)
        self.assertEqual(rep(src, 'a')['loss'], 0)
        self.assertEqual(rep(dst, 'a')['cogs'], 0)
        self.assertEqual(rep(dst, 'a')['loss'], 0)

    def test_transfer_unknown_sku_keyerror(self):
        'Kaynak defterde hiç olmayan sku için transfer_to KeyError fırlatır.'
        src = StockLedger()
        dst = StockLedger()
        src.receive('b', 1, 1)
        with self.assertRaises(KeyError):
            src.transfer_to(dst, 'a', 1)

    def test_transfer_insufficient_changes_both_ledgers(self):
        'Yetersiz stokta transfer_to ValueError fırlatır; kaynak on_hand 10 ve hedef rapor önceki haliyle aynı kalır.'
        src = StockLedger()
        dst = StockLedger()
        src.receive('a', 10, 100)
        dst.receive('b', 1, 1)
        before = dst.report()
        with self.assertRaises(ValueError):
            src.transfer_to(dst, 'a', 11)
        self.assertEqual(rep(src, 'a')['on_hand'], 10)
        self.assertEqual(dst.report(), before)

    def test_transfer_creates_sku_in_other_ledger(self):
        'Hedef defterde olmayan sku transfer_to ile oluşturulur; raporda on_hand 4, value 400, cogs 0, loss 0 olarak görünür.'
        src = StockLedger()
        dst = StockLedger()
        src.receive('a', 10, 100)
        src.transfer_to(dst, 'a', 4)
        self.assertEqual(dst.report()['a'], {'on_hand': 4, 'value': 400, 'cogs': 0, 'loss': 0})

    def test_failed_receive_not_registered(self):
        'Geçersiz receive (qty 0 veya unit_cost -1) ValueError fırlatır ve sku rapora eklenmez; report() boş kalır.'
        ledger = StockLedger()
        with self.assertRaises(ValueError):
            ledger.receive('a', 0, 100)
        with self.assertRaises(ValueError):
            ledger.receive('a', 1, -1)
        self.assertEqual(ledger.report(), {})

    def test_report_keys_exact(self):
        'report() her sku için tam olarak on_hand, value, cogs, loss anahtarlarını içerir.'
        ledger = StockLedger()
        ledger.receive('a', 1, 1)
        self.assertEqual(set(ledger.report()['a'].keys()), {'on_hand', 'value', 'cogs', 'loss'})

    def test_report_values_are_ints(self):
        'report() içindeki tüm değerler int tipindedir.'
        ledger = StockLedger()
        ledger.receive('a', 10, 100)
        ledger.receive('a', 5, 130)
        ledger.ship('a', 12)
        ledger.adjust('a', -1)
        for value in ledger.report()['a'].values():
            self.assertIsInstance(value, int)

    def test_report_empty_ledger(self):
        'Hiç işlem görmemiş defterin report() sonucu boş sözlüktür.'
        self.assertEqual(StockLedger().report(), {})

    def test_report_keeps_sku_after_full_ship(self):
        'Stoku tamamen biten sku raporda kalır: on_hand 0, value 0, cogs 500, loss 0.'
        ledger = StockLedger()
        ledger.receive('a', 5, 100)
        ledger.ship('a', 5)
        self.assertEqual(ledger.report()['a'], {'on_hand': 0, 'value': 0, 'cogs': 500, 'loss': 0})


if __name__ == '__main__':
    unittest.main()
