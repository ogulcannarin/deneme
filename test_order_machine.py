import unittest
from datetime import datetime, timezone
from order_machine import Order, OrderRepository

FIXED = datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc)
ALL_STATES = ['created', 'paid', 'shipped', 'delivered', 'cancelled', 'refunded']
ALLOWED = [
    ('created', 'paid'), ('created', 'cancelled'), ('paid', 'shipped'),
    ('paid', 'refunded'), ('shipped', 'delivered'), ('delivered', 'refunded'),
]
DISALLOWED = [
    ('created', 'shipped'), ('created', 'delivered'), ('created', 'refunded'),
    ('paid', 'delivered'), ('paid', 'cancelled'), ('shipped', 'refunded'),
    ('shipped', 'cancelled'), ('delivered', 'shipped'), ('delivered', 'paid'),
]
PATH_TO = {
    'created': [],
    'paid': ['paid'],
    'shipped': ['paid', 'shipped'],
    'delivered': ['paid', 'shipped', 'delivered'],
}


def fixed_clock():
    return FIXED


def walk(order, path):
    for s in path:
        order.transition(s)
    return order


class OrderMachineTests(unittest.TestCase):
    def test_new_order_starts_in_created_with_empty_history(self):
        '''Yeni Order'in durumu 'created' ve geçmişi boş bir liste olmalı.'''
        order = Order('o1', clock=fixed_clock)
        self.assertEqual(order.state, 'created')
        self.assertEqual(list(order.history), [])

    def test_allowed_transitions_change_state(self):
        '''Altı izinli geçişin her biri siparişi kaynak durumdan hedef duruma taşır ve altı durum adının tamamı kullanılır.'''
        seen = set()
        for src, dst in ALLOWED:
            with self.subTest(src=src, dst=dst):
                order = walk(Order('o', clock=fixed_clock), PATH_TO[src])
                self.assertEqual(order.state, src)
                order.transition(dst)
                self.assertEqual(order.state, dst)
            seen.update([src, dst])
        self.assertEqual(seen, set(ALL_STATES))

    def test_disallowed_transitions_raise_value_error(self):
        '''İzinsiz her geçiş ValueError verir ve durum kaynak durumda kalır.'''
        for src, dst in DISALLOWED:
            with self.subTest(src=src, dst=dst):
                order = walk(Order('o', clock=fixed_clock), PATH_TO[src])
                self.assertEqual(order.state, src)
                with self.assertRaises(ValueError):
                    order.transition(dst)
                self.assertEqual(order.state, src)

    def test_disallowed_transition_error_names_both_states_and_keeps_state(self):
        '''created'dan shipped'e izinsiz geçiş ValueError verir; mesaj 'created' ve 'shipped' adlarını içerir; durum ve geçmiş değişmez.'''
        order = Order('o', clock=fixed_clock)
        with self.assertRaises(ValueError) as cm:
            order.transition('shipped')
        message = str(cm.exception)
        self.assertIn('created', message)
        self.assertIn('shipped', message)
        self.assertEqual(order.state, 'created')
        self.assertEqual(list(order.history), [])

    def test_terminal_states_reject_every_transition(self):
        '''cancelled ve refunded durumuna ulaşıldıktan sonra her hedef durum (mevcut durum dahil) ValueError verir ve durum değişmez.'''
        for terminal, path in (('cancelled', ['cancelled']), ('refunded', ['paid', 'refunded'])):
            for dst in ALL_STATES:
                with self.subTest(terminal=terminal, dst=dst):
                    order = walk(Order('o', clock=fixed_clock), path)
                    self.assertEqual(order.state, terminal)
                    with self.assertRaises(ValueError):
                        order.transition(dst)
                    self.assertEqual(order.state, terminal)

    def test_history_records_previous_new_state_and_note(self):
        '''Her başarılı geçiş geçmişe önceki durum, yeni durum ve transition'a verilen note değerini içeren bir kayıt ekler.'''
        order = Order('o', clock=fixed_clock)
        order.transition('paid', note='paid by card')
        order.transition('shipped')
        history = list(order.history)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].from_state, 'created')
        self.assertEqual(history[0].to_state, 'paid')
        self.assertEqual(history[0].note, 'paid by card')
        self.assertEqual(history[1].from_state, 'paid')
        self.assertEqual(history[1].to_state, 'shipped')

    def test_history_note_is_none_when_not_given(self):
        '''transition'a not verilmezse geçmiş kaydının note değeri None olur.'''
        order = Order('o', clock=fixed_clock)
        order.transition('paid')
        self.assertEqual(len(order.history), 1)
        self.assertIsNone(order.history[0].note)

    def test_history_timestamps_come_from_clock(self):
        '''Her geçmiş kaydının timestamp değeri, o geçişte saat fonksiyonunun döndürdüğü değere eşittir.'''
        t1 = datetime(2024, 3, 1, 9, 0, tzinfo=timezone.utc)
        t2 = datetime(2024, 3, 1, 9, 30, tzinfo=timezone.utc)
        times = iter([t1, t2])
        order = Order('o', clock=lambda: next(times))
        order.transition('paid')
        order.transition('shipped')
        self.assertEqual([h.timestamp for h in order.history], [t1, t2])

    def test_history_entry_has_from_to_timestamp_and_note(self):
        '''Geçmiş kaydı from_state, to_state, timestamp ve note özniteliklerine sahiptir; değerler sırasıyla önceki durum, yeni durum, saatin değeri ve verilen nottur.'''
        order = Order('o', clock=fixed_clock)
        order.transition('paid', note='paid by card')
        self.assertEqual(len(order.history), 1)
        entry = order.history[0]
        self.assertEqual(entry.from_state, 'created')
        self.assertEqual(entry.to_state, 'paid')
        self.assertEqual(entry.timestamp, FIXED)
        self.assertEqual(entry.note, 'paid by card')

    def test_default_clock_records_datetime_timestamp(self):
        '''saat argümanı verilmezse timestamp, saat zamanı olan (timezone-aware) bir datetime'dır.'''
        order = Order('o')
        order.transition('paid')
        ts = order.history[0].timestamp
        self.assertIsInstance(ts, datetime)
        self.assertIsNotNone(ts.tzinfo)

    def test_history_holds_only_successful_transitions(self):
        '''Reddedilen bir geçiş geçmişe kayıt eklemez; geçmiş yalnızca başarılı geçişleri sırayla tutar.'''
        order = Order('o', clock=fixed_clock)
        order.transition('paid')
        with self.assertRaises(ValueError):
            order.transition('delivered')
        order.transition('shipped')
        self.assertEqual(
            [(h.from_state, h.to_state) for h in order.history],
            [('created', 'paid'), ('paid', 'shipped')],
        )

    def test_history_keeps_transition_order(self):
        '''paid, shipped, delivered, refunded sırasıyla yapılan geçişlerin to_state değerleri aynı sırayla geçmişte durur.'''
        order = Order('o', clock=fixed_clock)
        for s in ['paid', 'shipped', 'delivered', 'refunded']:
            order.transition(s)
        self.assertEqual([h.to_state for h in order.history], ['paid', 'shipped', 'delivered', 'refunded'])

    def test_repository_lists_orders_in_given_state_in_insertion_order(self):
        '''list_by_state yalnızca eklenen ve o anda o durumda olan siparişleri, eklenme sırasıyla döndürür.'''
        repo = OrderRepository()
        o1 = Order('o1', clock=fixed_clock)
        o2 = Order('o2', clock=fixed_clock)
        o3 = Order('o3', clock=fixed_clock)
        for o in (o1, o2, o3):
            repo.add(o)
        o1.transition('paid')
        o3.transition('paid')
        paid = repo.list_by_state('paid')
        self.assertEqual(len(paid), 2)
        self.assertIs(paid[0], o1)
        self.assertIs(paid[1], o3)
        created = repo.list_by_state('created')
        self.assertEqual(len(created), 1)
        self.assertIs(created[0], o2)

    def test_repository_reflects_orders_current_state(self):
        '''Bir sipariş geçiş yaptıktan sonra list_by_state onu eski durumda listelemez, yeni durumda listeler.'''
        repo = OrderRepository()
        order = Order('o', clock=fixed_clock)
        repo.add(order)
        self.assertEqual(list(repo.list_by_state('created')), [order])
        order.transition('paid')
        self.assertEqual(list(repo.list_by_state('created')), [])
        self.assertEqual(list(repo.list_by_state('paid')), [order])


if __name__ == '__main__':
    unittest.main()
