import unittest
from stock_lots import Lot, LotQueue
from stock_ledger import StockLedger


def queue_of(*pairs):
    q = LotQueue()
    for qty, cost in pairs:
        q.add(Lot(qty, cost))
    return q


class LotTests(unittest.TestCase):
    def test_lot_stores_qty_and_unit_cost(self):
        '''Lot(3, 130) exposes readable attributes qty 3 and unit_cost 130.'''
        lot = Lot(3, 130)
        self.assertEqual(lot.qty, 3)
        self.assertEqual(lot.unit_cost, 130)

    def test_lot_rejects_zero_qty(self):
        '''Lot(0, 100) raises ValueError because qty must be positive.'''
        with self.assertRaises(ValueError):
            Lot(0, 100)

    def test_lot_rejects_negative_qty(self):
        '''Lot(-1, 100) raises ValueError because qty must be positive.'''
        with self.assertRaises(ValueError):
            Lot(-1, 100)

    def test_lot_accepts_qty_one_and_zero_cost(self):
        '''Lot(1, 0) is accepted: qty 1 is the smallest positive qty and unit_cost 0 is allowed.'''
        lot = Lot(1, 0)
        self.assertEqual((lot.qty, lot.unit_cost), (1, 0))

    def test_lot_rejects_negative_unit_cost(self):
        '''Lot(1, -1) raises ValueError because unit_cost must not be negative.'''
        with self.assertRaises(ValueError):
            Lot(1, -1)


class LotQueueTests(unittest.TestCase):
    def test_add_appends_at_end(self):
        '''After add of (10,100) then (5,130), lots() lists (10,100) first and (5,130) last.'''
        q = LotQueue()
        q.add(Lot(10, 100))
        q.add(Lot(5, 130))
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_lots_oldest_first_splitting(self):
        'take_lots(qty) returns a list of Lot objects (qty, unit_cost), oldest first; take_lots(12) on lots (10,100),(5,130) returns pieces (10,100),(2,130) and lots() becomes [(3,130)].'
        q = queue_of((10, 100), (5, 130))
        pieces = q.take_lots(12)
        self.assertTrue(all(isinstance(p, Lot) for p in pieces))
        self.assertEqual([(p.qty, p.unit_cost) for p in pieces], [(10, 100), (2, 130)])
        self.assertEqual(q.lots(), [(3, 130)])

    def test_take_lots_exact_available_empties(self):
        'take_lots(qty) returns a list of Lot objects; take_lots(15) on lots (10,100),(5,130) is allowed, returns 2 pieces, and leaves available() 0 and lots() [].'
        q = queue_of((10, 100), (5, 130))
        pieces = q.take_lots(15)
        self.assertEqual(len(pieces), 2)
        self.assertEqual(q.available(), 0)
        self.assertEqual(q.lots(), [])

    def test_take_lots_zero_raises_and_keeps_queue(self):
        '''take_lots(0) raises ValueError and the queue keeps lots [(10,100)].'''
        q = queue_of((10, 100))
        with self.assertRaises(ValueError):
            q.take_lots(0)
        self.assertEqual(q.lots(), [(10, 100)])

    def test_take_lots_negative_raises(self):
        '''take_lots(-1) raises ValueError.'''
        q = queue_of((10, 100))
        with self.assertRaises(ValueError):
            q.take_lots(-1)

    def test_take_lots_over_available_raises_unchanged(self):
        '''take_lots(16) on 15 available units raises ValueError and leaves lots unchanged.'''
        q = queue_of((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take_lots(16)
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_returns_total_cost(self):
        '''take(12) on (10,100),(5,130) returns 1260 and leaves [(3,130)].'''
        q = queue_of((10, 100), (5, 130))
        self.assertEqual(q.take(12), 1260)
        self.assertEqual(q.lots(), [(3, 130)])

    def test_take_over_available_raises(self):
        '''take(16) on 15 available units raises ValueError and leaves lots unchanged.'''
        q = queue_of((10, 100), (5, 130))
        with self.assertRaises(ValueError):
            q.take(16)
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])

    def test_take_zero_raises(self):
        '''take(0) raises ValueError.'''
        q = queue_of((10, 100))
        with self.assertRaises(ValueError):
            q.take(0)

    def test_available_counts_units(self):
        '''available() is 15 for (10,100),(5,130) and 3 after take(12).'''
        q = queue_of((10, 100), (5, 130))
        self.assertEqual(q.available(), 15)
        q.take(12)
        self.assertEqual(q.available(), 3)

    def test_empty_queue_available_zero_value_zero(self):
        '''A new LotQueue has available() 0, value() 0 and lots() []. '''
        q = LotQueue()
        self.assertEqual(q.available(), 0)
        self.assertEqual(q.value(), 0)
        self.assertEqual(q.lots(), [])

    def test_value_sums_remaining(self):
        '''After take(12) on (10,100),(5,130), value() is 390.'''
        q = queue_of((10, 100), (5, 130))
        q.take(12)
        self.assertEqual(q.value(), 390)

    def test_lots_lists_pairs_oldest_first(self):
        '''lots() returns [(10,100),(5,130)] for those two lots added in that order.'''
        q = queue_of((10, 100), (5, 130))
        self.assertEqual(q.lots(), [(10, 100), (5, 130)])


class StockLedgerTests(unittest.TestCase):
    def test_names_work_together(self):
        "LotQueue.add(Lot) then take(2) returns total cost 10 for Lot(2,5); StockLedger.receive('x', 2, 5) makes report()['x']['value'] equal 10. Report keys: on_hand, value, cogs, loss."
        q = LotQueue()
        q.add(Lot(2, 5))
        self.assertEqual(q.take(2), 10)
        l = StockLedger()
        l.receive('x', 2, 5)
        self.assertEqual(l.report()['x']['value'], 10)

    def test_receive_adds_new_lot_to_sku_queue(self):
        '''Two receive('x',5,10) calls give report x on_hand 10 and value 100.'''
        l = StockLedger()
        l.receive('x', 5, 10)
        l.receive('x', 5, 10)
        r = l.report()
        self.assertEqual(r['x']['on_hand'], 10)
        self.assertEqual(r['x']['value'], 100)

    def test_example_ship_cost_and_remaining(self):
        '''receive 10@100 and 5@130, ship(12) returns 1260; report x is on_hand 3, value 390, cogs 1260, loss 0.'''
        l = StockLedger()
        l.receive('x', 10, 100)
        l.receive('x', 5, 130)
        self.assertEqual(l.ship('x', 12), 1260)
        self.assertEqual(l.report(), {'x': {'on_hand': 3, 'value': 390, 'cogs': 1260, 'loss': 0}})

    def test_ship_exact_stock_allowed(self):
        "After receive('x', 4, 50), ship('x', 4) is allowed, returns 200, and report()['x']['on_hand'] is 0; report keys are on_hand, value, cogs, loss."
        l = StockLedger()
        l.receive('x', 4, 50)
        self.assertEqual(l.ship('x', 4), 200)
        self.assertEqual(l.report()['x']['on_hand'], 0)

    def test_ship_cost_accumulates_in_cogs(self):
        "After receive('x', 10, 100), ship('x', 2) then ship('x', 3); report()['x']['cogs'] is 500 and report()['x']['on_hand'] is 5. Report keys: on_hand, value, cogs, loss."
        l = StockLedger()
        l.receive('x', 10, 100)
        l.ship('x', 2)
        l.ship('x', 3)
        self.assertEqual(l.report()['x']['cogs'], 500)
        self.assertEqual(l.report()['x']['on_hand'], 5)

    def test_ship_zero_raises(self):
        '''ship('x', 0) raises ValueError and report x is unchanged.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        with self.assertRaises(ValueError):
            l.ship('x', 0)
        self.assertEqual(l.report()['x'], {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_ship_insufficient_raises_and_changes_nothing(self):
        '''ship('x', 6) with 5 on hand raises ValueError; report x keeps on_hand 5 and cogs 0.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        with self.assertRaises(ValueError):
            l.ship('x', 6)
        self.assertEqual(l.report()['x'], {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_ship_unknown_sku_raises_keyerror(self):
        '''ship on a sku never received raises KeyError.'''
        l = StockLedger()
        with self.assertRaises(KeyError):
            l.ship('nope', 1)

    def test_adjust_unknown_sku_raises_keyerror(self):
        '''adjust on a sku never received raises KeyError.'''
        l = StockLedger()
        with self.assertRaises(KeyError):
            l.adjust('nope', -1)

    def test_transfer_unknown_sku_keyerror(self):
        '''transfer_to for a sku never seen in the source ledger raises KeyError.'''
        src = StockLedger()
        src.receive('x', 1, 100)
        with self.assertRaises(KeyError):
            src.transfer_to(StockLedger(), 'zzz', 1)

    def test_skus_have_separate_queues(self):
        '''Shipping from sku a leaves sku b with on_hand 5 and value 100.'''
        l = StockLedger()
        l.receive('a', 5, 10)
        l.receive('b', 5, 20)
        l.ship('a', 3)
        self.assertEqual(l.report()['b']['on_hand'], 5)
        self.assertEqual(l.report()['b']['value'], 100)

    def test_receive_invalid_qty_raises_and_registers_nothing(self):
        '''receive('x', 0, 100) raises ValueError and the report stays empty.'''
        l = StockLedger()
        with self.assertRaises(ValueError):
            l.receive('x', 0, 100)
        self.assertEqual(l.report(), {})

    def test_receive_negative_cost_raises(self):
        '''receive('x', 1, -1) raises ValueError.'''
        l = StockLedger()
        with self.assertRaises(ValueError):
            l.receive('x', 1, -1)

    def test_adjust_negative_adds_loss_fifo(self):
        '''adjust('x', -12) on 10@100 and 5@130 adds loss 1260, leaves cogs 0 and on_hand 3.'''
        l = StockLedger()
        l.receive('x', 10, 100)
        l.receive('x', 5, 130)
        l.adjust('x', -12)
        self.assertEqual(l.report()['x'], {'on_hand': 3, 'value': 390, 'cogs': 0, 'loss': 1260})

    def test_adjust_negative_insufficient_raises_unchanged(self):
        '''adjust('x', -6) with 5 on hand raises ValueError; loss stays 0 and on_hand 5.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        with self.assertRaises(ValueError):
            l.adjust('x', -6)
        self.assertEqual(l.report()['x'], {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})

    def test_adjust_negative_exact_stock_allowed(self):
        '''adjust('x', -5) with exactly 5 on hand is allowed: loss 500 and on_hand 0.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        l.adjust('x', -5)
        self.assertEqual(l.report()['x'], {'on_hand': 0, 'value': 0, 'cogs': 0, 'loss': 500})

    def test_adjust_zero_raises(self):
        '''adjust('x', 0) raises ValueError.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        with self.assertRaises(ValueError):
            l.adjust('x', 0)

    def test_adjust_positive_uses_newest_on_hand_lot_cost(self):
        '''After 10@100, 5@130 and ship 12, adjust('x', 2) adds lot (2,130); report is on_hand 5, value 650.'''
        l = StockLedger()
        l.receive('x', 10, 100)
        l.receive('x', 5, 130)
        l.ship('x', 12)
        l.adjust('x', 2)
        self.assertEqual(l.report()['x'], {'on_hand': 5, 'value': 650, 'cogs': 1260, 'loss': 0})

    def test_adjust_positive_with_no_lot_on_hand_raises(self):
        '''After receive 5@100 and ship 5, adjust('x', 2) raises ValueError; cogs stays 500 and on_hand 0.'''
        l = StockLedger()
        l.receive('x', 5, 100)
        l.ship('x', 5)
        with self.assertRaises(ValueError):
            l.adjust('x', 2)
        self.assertEqual(l.report()['x'], {'on_hand': 0, 'value': 0, 'cogs': 500, 'loss': 0})

    def test_transfer_moves_pieces_keeping_costs_and_order(self):
        '''sku 'x' in both ledgers: transfer_to(dst,'x',12) from 10@100,5@130 onto dst holding 2@50 leaves src on_hand 3, dst on_hand 14 value 1360; dst.ship('x',2)=100, ship('x',10)=1000.'''
        src = StockLedger()
        src.receive('x', 10, 100)
        src.receive('x', 5, 130)
        dst = StockLedger()
        dst.receive('x', 2, 50)
        src.transfer_to(dst, 'x', 12)
        self.assertEqual(src.report()['x']['on_hand'], 3)
        self.assertEqual(dst.report()['x']['on_hand'], 14)
        self.assertEqual(dst.report()['x']['value'], 1360)
        self.assertEqual(dst.ship('x', 2), 100)
        self.assertEqual(dst.ship('x', 10), 1000)
        self.assertEqual(dst.report()['x']['value'], 260)

    def test_transfer_does_not_change_cogs_or_loss(self):
        "transfer_to does not alter cogs or loss; report()['x'] is a dict with exactly keys on_hand, value, cogs, loss, and the destination's 'x' report has cogs 0 and loss 0."
        src = StockLedger()
        src.receive('x', 10, 100)
        src.ship('x', 2)
        src.adjust('x', -1)
        dst = StockLedger()
        src.transfer_to(dst, 'x', 3)
        self.assertEqual(src.report()['x'], {'on_hand': 4, 'value': 400, 'cogs': 200, 'loss': 100})
        self.assertEqual(dst.report()['x'], {'on_hand': 3, 'value': 300, 'cogs': 0, 'loss': 0})

    def test_transfer_creates_queue_in_other(self):
        '''Transfer of 3 units into a ledger that never had sku x gives it report x on_hand 3 and value 300.'''
        src = StockLedger()
        src.receive('x', 10, 100)
        dst = StockLedger()
        src.transfer_to(dst, 'x', 3)
        self.assertEqual(dst.report()['x'], {'on_hand': 3, 'value': 300, 'cogs': 0, 'loss': 0})

    def test_transfer_insufficient_changes_nothing_in_either(self):
        "transfer_to('x', 6) on a source with 5 units raises ValueError and leaves both ledgers unchanged; report()['x'] keys are exactly on_hand, value, cogs, loss."
        src = StockLedger()
        src.receive('x', 5, 100)
        dst = StockLedger()
        dst.receive('x', 1, 50)
        with self.assertRaises(ValueError):
            src.transfer_to(dst, 'x', 6)
        self.assertEqual(src.report()['x'], {'on_hand': 5, 'value': 500, 'cogs': 0, 'loss': 0})
        self.assertEqual(dst.report()['x'], {'on_hand': 1, 'value': 50, 'cogs': 0, 'loss': 0})

    def test_transfer_zero_raises(self):
        '''transfer_to of 0 units raises ValueError.'''
        src = StockLedger()
        src.receive('x', 5, 100)
        with self.assertRaises(ValueError):
            src.transfer_to(StockLedger(), 'x', 0)

    def test_report_includes_every_sku_ever_seen_with_four_keys(self):
        '''After receive a and b and shipping all of a, report has both skus, each with exactly the keys on_hand, value, cogs, loss.'''
        l = StockLedger()
        l.receive('a', 5, 10)
        l.receive('b', 5, 20)
        l.ship('a', 5)
        r = l.report()
        self.assertEqual(r, {
            'a': {'on_hand': 0, 'value': 0, 'cogs': 50, 'loss': 0},
            'b': {'on_hand': 5, 'value': 100, 'cogs': 0, 'loss': 0},
        })

    def test_report_empty_ledger(self):
        '''A new StockLedger reports an empty dict.'''
        self.assertEqual(StockLedger().report(), {})


if __name__ == '__main__':
    unittest.main()
