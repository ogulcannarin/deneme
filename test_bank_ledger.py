import unittest
from decimal import Decimal

from bank_models import Transaction
from bank_ledger import Ledger
from bank_service import AccountService
from bank_statement import StatementReport

D = Decimal
UNKNOWN = 987654


class BankTests(unittest.TestCase):
    def test_open_account_starts_at_zero(self):
        "open_account(owner) returns an int id; owner(id) returns the given name (e.g. 'Ali'); balance(id) returns Decimal('0') (a Decimal instance), not a float or int."
        s = AccountService()
        aid = s.open_account('Ali')
        self.assertIsInstance(aid, int)
        self.assertEqual(s.owner(aid), 'Ali')
        self.assertEqual(s.balance(aid), D('0'))
        self.assertIsInstance(s.balance(aid), Decimal)

    def test_deposit_increases_balance(self):
        '''deposit(id, Decimal('100.50')) sonrasi balance(id) Decimal('100.50') olur ve Decimal tipindedir.'''
        s = AccountService()
        aid = s.open_account('Ali')
        s.deposit(aid, D('100.50'))
        self.assertEqual(s.balance(aid), D('100.50'))
        self.assertIsInstance(s.balance(aid), Decimal)

    def test_withdraw_decreases_balance(self):
        '''100 yatirildiktan sonra withdraw(id, Decimal('30.25')) bakiyeyi Decimal('69.75') yapar.'''
        s = AccountService()
        aid = s.open_account('Ali')
        s.deposit(aid, D('100'))
        s.withdraw(aid, D('30.25'))
        self.assertEqual(s.balance(aid), D('69.75'))

    def test_transfer_moves_amount_keeps_total(self):
        '''transfer(a, b, 40) a bakiyesini 60, b bakiyesini 40 yapar; iki bakiyenin toplami 100 kalir.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('100'))
        s.transfer(a, b, D('40'))
        self.assertEqual(s.balance(a), D('60'))
        self.assertEqual(s.balance(b), D('40'))
        self.assertEqual(s.balance(a) + s.balance(b), D('100'))

    def test_non_positive_amount_rejected(self):
        '''Sifir ve negatif tutar deposit, withdraw ve transfer icin ValueError verir; hic bakiye degismez.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('100'))
        for bad in (D('0'), D('-5')):
            with self.assertRaises(ValueError):
                s.deposit(a, bad)
            with self.assertRaises(ValueError):
                s.withdraw(a, bad)
            with self.assertRaises(ValueError):
                s.transfer(a, b, bad)
        self.assertEqual(s.balance(a), D('100'))
        self.assertEqual(s.balance(b), D('0'))

    def test_tiny_amount_kept_exact(self):
        '''Tutar Decimal('0.001') aynen saklanir (str olarak '0.001'); yuvarlanmaz ve pozitif kabul edilir.'''
        s = AccountService()
        aid = s.open_account('A')
        s.deposit(aid, D('0.001'))
        self.assertEqual(str(s.balance(aid)), '0.001')
        s.withdraw(aid, D('0.001'))
        self.assertEqual(s.balance(aid), D('0'))

    def test_withdraw_exact_balance_boundary(self):
        '''Bakiye 10 iken 10 cekilebilir (bakiye 0 olur); 10.01 cekme ValueError verir ve bakiye 10 kalir.'''
        s = AccountService()
        aid = s.open_account('A')
        s.deposit(aid, D('10'))
        with self.assertRaises(ValueError):
            s.withdraw(aid, D('10.01'))
        self.assertEqual(s.balance(aid), D('10'))
        s.withdraw(aid, D('10'))
        self.assertEqual(s.balance(aid), D('0'))

    def test_excess_withdraw_and_transfer_rejected(self):
        '''Bakiyeden fazla cekme ve transfer ValueError verir; iki hesabin bakiyesi de degismez.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('40'))
        with self.assertRaises(ValueError):
            s.withdraw(a, D('50'))
        with self.assertRaises(ValueError):
            s.transfer(a, b, D('50'))
        self.assertEqual(s.balance(a), D('40'))
        self.assertEqual(s.balance(b), D('0'))

    def test_failed_operations_not_recorded(self):
        '''Basarisiz withdraw, transfer ve deposit defterde kayit birakmaz; hesaplarin islem listesi degismez.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('40'))
        before_a = len(s.entries(a))
        with self.assertRaises(ValueError):
            s.withdraw(a, D('50'))
        with self.assertRaises(ValueError):
            s.transfer(a, b, D('50'))
        with self.assertRaises(ValueError):
            s.deposit(a, D('-1'))
        self.assertEqual(len(s.entries(a)), before_a)
        self.assertEqual(len(s.entries(b)), 0)

    def test_unknown_account_raises_keyerror(self):
        '''Bilinmeyen hesap id'si ile balance, owner, deposit, withdraw, transfer (gonderen ya da alan), entries ve ekstre KeyError verir; bilinen hesap etkilenmez.'''
        s = AccountService()
        a = s.open_account('A')
        s.deposit(a, D('1'))
        self.assertEqual(s.balance(a), D('1'))
        calls = [
            lambda: s.balance(UNKNOWN),
            lambda: s.owner(UNKNOWN),
            lambda: s.deposit(UNKNOWN, D('1')),
            lambda: s.withdraw(UNKNOWN, D('1')),
            lambda: s.transfer(a, UNKNOWN, D('1')),
            lambda: s.transfer(UNKNOWN, a, D('1')),
            lambda: s.entries(UNKNOWN),
            lambda: StatementReport.build(s, UNKNOWN),
        ]
        for call in calls:
            with self.assertRaises(KeyError):
                call()
        self.assertEqual(s.balance(a), D('1'))
        self.assertEqual(len(s.entries(a)), 1)

    def test_ledger_assigns_sequence_and_filters_by_account(self):
        '''Ledger.record sira numarasini 1'den baslatip birer artirir; entries(hesap) yalniz o hesabin islemlerini sirayla dondurur.'''
        led = Ledger()
        t1 = led.record('deposit', D('100'), 1)
        t2 = led.record('transfer', D('20'), 1, 2)
        t3 = led.record('deposit', D('5'), 2)
        self.assertIsInstance(t1, Transaction)
        self.assertEqual([t1.seq, t2.seq, t3.seq], [1, 2, 3])
        self.assertEqual([t.seq for t in led.entries(1)], [1, 2])
        self.assertEqual([t.seq for t in led.entries(2)], [2, 3])
        self.assertEqual(t2.kind, 'transfer')
        self.assertEqual(t2.account_id, 1)
        self.assertEqual(t2.counterparty_id, 2)
        self.assertEqual(t2.amount, D('20'))

    def test_transfer_recorded_once_for_both_accounts(self):
        '''Bir transfer defterde tek kayit olur; bu kayit hem gonderen hem alan hesabin islem listesinde gorunur.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('100'))
        s.transfer(a, b, D('20'))
        ea = s.entries(a)
        eb = s.entries(b)
        self.assertEqual([t.kind for t in ea], ['deposit', 'transfer'])
        self.assertEqual([t.kind for t in eb], ['transfer'])
        self.assertEqual(ea[1].seq, eb[0].seq)
        self.assertEqual(eb[0].amount, D('20'))
        self.assertEqual(eb[0].account_id, a)
        self.assertEqual(eb[0].counterparty_id, b)

    def test_ledger_entries_per_account_in_order(self):
        "entries(account_id) returns a sequence of ledger entries with attributes seq, kind ('deposit','withdraw','transfer'), amount; global seq numbers start at 1; each account's entries are ordered by seq."
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('100'))
        s.withdraw(a, D('30'))
        s.deposit(b, D('10'))
        s.transfer(a, b, D('20'))
        ea = s.entries(a)
        self.assertEqual([t.seq for t in ea], [1, 2, 4])
        self.assertEqual([t.kind for t in ea], ['deposit', 'withdraw', 'transfer'])
        self.assertEqual(ea[0].amount, D('100'))
        eb = s.entries(b)
        self.assertEqual([t.seq for t in eb], [3, 4])
        self.assertEqual([t.kind for t in eb], ['deposit', 'transfer'])

    def test_statement_rows_balance_after(self):
        '''Ekstre hesabin islemlerini sirayla listeler; her satirin balance_after degeri o islemden sonraki Decimal bakiyedir.'''
        s = AccountService()
        a = s.open_account('A')
        b = s.open_account('B')
        s.deposit(a, D('100'))
        s.withdraw(a, D('30'))
        s.deposit(b, D('10'))
        s.transfer(a, b, D('20'))
        rows_a = StatementReport.build(s, a)
        self.assertEqual([r.seq for r in rows_a], [1, 2, 4])
        self.assertEqual([r.kind for r in rows_a], ['deposit', 'withdraw', 'transfer'])
        self.assertEqual([r.balance_after for r in rows_a], [D('100'), D('70'), D('50')])
        for r in rows_a:
            self.assertIsInstance(r.balance_after, Decimal)
        self.assertEqual(rows_a[-1].balance_after, s.balance(a))
        rows_b = StatementReport.build(s, b)
        self.assertEqual([r.kind for r in rows_b], ['deposit', 'transfer'])
        self.assertEqual([r.balance_after for r in rows_b], [D('10'), D('30')])


if __name__ == '__main__':
    unittest.main()
