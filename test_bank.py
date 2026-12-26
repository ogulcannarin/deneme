import unittest
from bank import Bank


class Flaky(float):
    '''Bakiye olarak kullanilan, toplama islemi her zaman hata veren sayi.'''
    def __add__(self, other):
        raise RuntimeError('simulated failure')

    def __radd__(self, other):
        raise RuntimeError('simulated failure')


class BankTest(unittest.TestCase):
    def make(self):
        bank = Bank()
        bank.open_account('a', 100)
        bank.open_account('b', 50)
        return bank

    def test_balance_returns_opened_amount(self):
        '''open_account ile acilan hesabin balance(account_id) degeri, verilen initial_balance'a esittir.'''
        bank = self.make()
        self.assertEqual(bank.balance('a'), 100)
        self.assertEqual(bank.balance('b'), 50)

    def test_balance_unknown_account_keyerror(self):
        '''Acilmamis bir hesap icin balance cagrisi KeyError firlatir.'''
        with self.assertRaises(KeyError):
            self.make().balance('zz')

    def test_transfer_moves_amount(self):
        '''transfer(from_id, to_id, amount) kaynagi amount kadar azaltir, hedefi amount kadar arttirir ve None dondurur.'''
        bank = self.make()
        result = bank.transfer('a', 'b', 30)
        self.assertIsNone(result)
        self.assertEqual(bank.balance('a'), 70)
        self.assertEqual(bank.balance('b'), 80)

    def test_transfer_whole_balance_allowed(self):
        '''Kaynak bakiyesinin tamami (100) transfer edilebilir; kaynak bakiyesi 0 olur.'''
        bank = self.make()
        bank.transfer('a', 'b', 100)
        self.assertEqual(bank.balance('a'), 0)
        self.assertEqual(bank.balance('b'), 150)

    def test_overdraw_rejected_valueerror_no_change(self):
        '''Kaynak bakiyesinden bir fazla (101 > 100) transfer ValueError firlatir ve hicbir bakiye degismez.'''
        bank = self.make()
        with self.assertRaises(ValueError):
            bank.transfer('a', 'b', 101)
        self.assertEqual(bank.balance('a'), 100)
        self.assertEqual(bank.balance('b'), 50)

    def test_missing_account_keyerror_no_change(self):
        '''Kaynak veya hedef hesap yoksa transfer KeyError firlatir ve hicbir bakiye degismez.'''
        bank = self.make()
        with self.assertRaises(KeyError):
            bank.transfer('zz', 'b', 10)
        with self.assertRaises(KeyError):
            bank.transfer('a', 'zz', 10)
        self.assertEqual(bank.balance('a'), 100)
        self.assertEqual(bank.balance('b'), 50)

    def test_failure_after_debit_restores_source(self):
        '''Kaynak debit edildikten sonra hedef kredilenirken hata olursa, transfer tum degisikliklerini geri alir: kaynak 100, hedef 50 kalir.'''
        bank = Bank()
        bank.open_account('a', 100)
        bank.open_account('b', Flaky(50.0))
        with self.assertRaises(RuntimeError):
            bank.transfer('a', 'b', 30)
        self.assertEqual(bank.balance('a'), 100)
        self.assertEqual(bank.balance('b'), 50)

    def test_repeated_transfers_never_negative(self):
        '''Ayni hesaptan tekrar tekrar transfer yapildiginda hicbir bakiye negatif olmaz; yetersiz bakiyeli transferler ValueError ile reddedilir.'''
        bank = Bank()
        bank.open_account('a', 10)
        bank.open_account('b', 0)
        rejected = 0
        for _ in range(20):
            try:
                bank.transfer('a', 'b', 3)
            except ValueError:
                rejected += 1
            self.assertGreaterEqual(bank.balance('a'), 0)
            self.assertGreaterEqual(bank.balance('b'), 0)
        self.assertEqual(rejected, 17)
        self.assertEqual(bank.balance('a'), 1)
        self.assertEqual(bank.balance('b'), 9)

    def test_opposite_direction_transfers_complete(self):
        '''Ayni iki hesap arasinda karsilikli yonlerde ardisik transferler tamamlanir ve toplam bakiye korunur.'''
        bank = self.make()
        bank.transfer('a', 'b', 60)
        bank.transfer('b', 'a', 110)
        bank.transfer('a', 'b', 150)
        self.assertEqual(bank.balance('a'), 0)
        self.assertEqual(bank.balance('b'), 150)
