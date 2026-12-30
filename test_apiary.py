import datetime
import unittest
import uuid

from apiary_store import Store
from program_runner import run_program


def new_path():
    return '/tmp/apiary_' + uuid.uuid4().hex + '.json'


def D(y, m, day):
    return datetime.date(y, m, day)


class HiveTests(unittest.TestCase):
    def test_add_hive_ids_start_at_one(self):
        "Store.add_hive('Kovan 1') ilk kovan için 1, sonra add_hive('Kovan 2') 2 tam sayısını döndürmeli."
        s = Store(new_path())
        self.assertEqual(s.add_hive('Kovan 1'), 1)
        self.assertEqual(s.add_hive('Kovan 2'), 2)

    def test_add_hive_blank_name_refused(self):
        '''add_hive with an empty name or only spaces raises ValueError.'''
        s = Store(new_path())
        with self.assertRaises(ValueError):
            s.add_hive('')
        with self.assertRaises(ValueError):
            s.add_hive('   ')

    def test_hive_name_of_several_words_accepted(self):
        '''add_hive accepts the name Ana Kovan 3, which is then a key of per_hive after a harvest.'''
        s = Store(new_path())
        s.add_hive('Ana Kovan 3')
        s.add_harvest(1, 2.5, D(2026, 8, 1))
        self.assertIn('Ana Kovan 3', s.honey_on_hand()['per_hive'])

    def test_add_maintenance_unknown_hive_keyerror(self):
        "Store.add_maintenance(99, date(2026,5,3), 'queen check') gibi var olmayan kovan id'si ile çağrıldığında KeyError fırlatmalı."
        s = Store(new_path())
        with self.assertRaises(KeyError):
            s.add_maintenance(99, D(2026, 5, 3), 'queen check')

    def test_never_maintained_hives_listed_in_id_order(self):
        '''hives_not_checked_since(30, 2026-06-01) with two hives never maintained returns ['Kovan 1', 'Kovan 2'].'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_hive('Kovan 2')
        self.assertEqual(s.hives_not_checked_since(30, D(2026, 6, 1)), ['Kovan 1', 'Kovan 2'])

    def test_maintained_exactly_days_ago_not_listed(self):
        "Kovan 1 (2026-05-02 bakım) için hives_not_checked_since(30, date(2026,6,1)) [] ve (29, ...) ['Kovan 1'] döndürmeli; sonuç kovan adlarının listesi."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_maintenance(1, D(2026, 5, 2), 'temizlik')
        self.assertEqual(s.hives_not_checked_since(30, D(2026, 6, 1)), [])
        self.assertEqual(s.hives_not_checked_since(29, D(2026, 6, 1)), ['Kovan 1'])

    def test_zero_days_accepted(self):
        "add_hive('Kovan 1') ve add_hive('Kovan 2'); Kovan 1 2026-06-01, Kovan 2 2026-05-31 bakım; hives_not_checked_since(0, date(2026,6,1)) ['Kovan 2'] döndürmeli."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_hive('Kovan 2')
        s.add_maintenance(1, D(2026, 6, 1), 'temizlik')
        s.add_maintenance(2, D(2026, 5, 31), 'temizlik')
        self.assertEqual(s.hives_not_checked_since(0, D(2026, 6, 1)), ['Kovan 2'])

    def test_negative_days_refused(self):
        'add_hive(Kovan 1) sonrası hives_not_checked_since(-1, date(2026,6,1)) ValueError fırlatmalı.'
        s = Store(new_path())
        s.add_hive('Kovan 1')
        with self.assertRaises(ValueError):
            s.hives_not_checked_since(-1, D(2026, 6, 1))

    def test_latest_maintenance_entry_counts(self):
        "Kovan 1'in eski ve yeni bakımı varsa (2026-06-05) listelenmemeli; yalnız eski bakımı olan Kovan 2 hives_not_checked_since(30, date(2026,6,10)) ile ['Kovan 2'] dönmeli."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_hive('Kovan 2')
        s.add_maintenance(1, D(2026, 1, 1), 'eski')
        s.add_maintenance(1, D(2026, 6, 5), 'yeni')
        s.add_maintenance(2, D(2026, 1, 1), 'eski')
        self.assertEqual(s.hives_not_checked_since(30, D(2026, 6, 10)), ['Kovan 2'])

    def test_harvests_add_up(self):
        '''Harvests of 12.5 and 2.5 kg from Kovan 1 and 4.0 kg from Kovan 2 give per_hive 15.0 and 4.0 and total 19.0.'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_hive('Kovan 2')
        s.add_harvest(1, 12.5, D(2026, 8, 1))
        s.add_harvest(1, 2.5, D(2026, 8, 2))
        s.add_harvest(2, 4.0, D(2026, 8, 3))
        h = s.honey_on_hand()
        self.assertAlmostEqual(h['per_hive']['Kovan 1'], 15.0)
        self.assertAlmostEqual(h['per_hive']['Kovan 2'], 4.0)
        self.assertAlmostEqual(h['total'], 19.0)

    def test_harvest_zero_or_negative_refused(self):
        'add_hive(Kovan 1) sonrası add_harvest(1, 0, date(2026,8,1)) ve add_harvest(1, -1, date(2026,8,1)) ValueError fırlatmalı.'
        s = Store(new_path())
        s.add_hive('Kovan 1')
        with self.assertRaises(ValueError):
            s.add_harvest(1, 0, D(2026, 8, 1))
        with self.assertRaises(ValueError):
            s.add_harvest(1, -1, D(2026, 8, 1))

    def test_harvest_small_positive_accepted(self):
        "add_hive('Kovan 1') sonrası add_harvest(1, 0.5, date(2026,8,1)) kabul edilmeli; honey_on_hand()['total'] 0.5 olmalı."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 0.5, D(2026, 8, 1))
        self.assertAlmostEqual(s.honey_on_hand()['total'], 0.5)

    def test_harvest_unknown_hive_keyerror(self):
        '''add_harvest for an unknown hive id raises KeyError.'''
        s = Store(new_path())
        with self.assertRaises(KeyError):
            s.add_harvest(7, 2.0, D(2026, 8, 1))

    def test_empty_store_honey_total_zero(self):
        '''A new store with no harvests has honey_on_hand total 0.0.'''
        s = Store(new_path())
        self.assertAlmostEqual(s.honey_on_hand()['total'], 0.0)


class SalesTests(unittest.TestCase):
    def test_sale_reduces_total_honey(self):
        "add_hive('Kovan 1'), add_harvest(1, 10.0, date(2026,8,1)) sonrası add_sale('Ali Yılmaz', 4.0, 80.0, date(2026,8,10), False); honey_on_hand()['total'] 6.0 olmalı."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        self.assertAlmostEqual(s.honey_on_hand()['total'], 6.0)

    def test_sale_of_exact_stock_allowed(self):
        "add_hive('Kovan 1'), add_harvest(1, 5.0, date(2026,8,1)) sonrası add_sale('Ali Yılmaz', 5.0, 80.0, date(2026,8,10), True) kabul edilmeli; honey_on_hand()['total'] 0.0 olmalı."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 5.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 5.0, 80.0, D(2026, 8, 10), True)
        self.assertAlmostEqual(s.honey_on_hand()['total'], 0.0)

    def test_sale_above_stock_refused_nothing_recorded(self):
        "add_hive('Kovan 1'), add_harvest(1, 5.0, date(2026,8,1)) sonrası add_sale('Ali Yılmaz', 5.5, 80.0, date(2026,8,10), False) ValueError fırlatmalı; honey_on_hand()['total'] 5.0 kalmalı."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 5.0, D(2026, 8, 1))
        with self.assertRaises(ValueError):
            s.add_sale('Ali Yılmaz', 5.5, 80.0, D(2026, 8, 10), False)
        self.assertAlmostEqual(s.honey_on_hand()['total'], 5.0)

    def test_sale_kg_zero_or_negative_refused(self):
        "add_hive('Kovan 1'), add_harvest(1, 5.0, date(2026,8,1)) sonrası add_sale('Ali Yılmaz', 0, 80.0, date(2026,8,10), False) ve kg -1 ile aynı çağrı ValueError fırlatmalı."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 5.0, D(2026, 8, 1))
        with self.assertRaises(ValueError):
            s.add_sale('Ali Yılmaz', 0, 80.0, D(2026, 8, 10), False)
        with self.assertRaises(ValueError):
            s.add_sale('Ali Yılmaz', -1, 80.0, D(2026, 8, 10), False)

    def test_sale_negative_price_refused(self):
        '''After add_hive(Kovan 1) and add_harvest(1, 5.0, date(2026,8,1)), add_sale(Ali Yılmaz, 1.0, -1.0, date(2026,8,10), False) raises ValueError.'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 5.0, D(2026, 8, 1))
        with self.assertRaises(ValueError):
            s.add_sale('Ali Yılmaz', 1.0, -1.0, D(2026, 8, 10), False)

    def test_sale_zero_price_accepted(self):
        '''After add_hive(Kovan 1) and add_harvest(1, 5.0, date(2026,8,1)), add_sale(Ali Yılmaz, 2.0, 0.0, date(2026,8,10), False) is accepted: total 3.0 and debt of Ali Yılmaz 0.0.'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 5.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 2.0, 0.0, D(2026, 8, 10), False)
        self.assertAlmostEqual(s.honey_on_hand()['total'], 3.0)
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 0.0)

    def test_unpaid_sale_debt_is_kg_times_price(self):
        '''After add_hive(Kovan 1) and add_harvest(1, 10.0, date(2026,8,1)), add_sale(Ali Yılmaz, 4.0, 80.0, date(2026,8,10), False) gives debt of Ali Yılmaz 320.0.'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 320.0)

    def test_paid_sale_creates_no_debt(self):
        '''add_hive(Kovan 1), add_harvest(1, 10.0, date(2026,8,1)) sonrası add_sale(Veli Demir, 2.0, 50.0, date(2026,8,10), True): debt(Veli Demir) 0.0 ve debts() {} olmalı.'''
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Veli Demir', 2.0, 50.0, D(2026, 8, 10), True)
        self.assertAlmostEqual(s.debt('Veli Demir'), 0.0)
        self.assertEqual(s.debts(), {})

    def test_payment_reduces_debt(self):
        "record_payment lowers the debt by the amount: hive 'Kovan 1' harvest 10.0; unpaid sale Ali Yılmaz 4.0 kg at 80.0 (debt 320.0); pay 120.0 leaves debt('Ali Yılmaz') 200.0."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.record_payment('Ali Yılmaz', 120.0, D(2026, 9, 1))
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 200.0)

    def test_payment_equal_to_debt_allowed(self):
        "record_payment of exactly the debt is accepted: hive 'Kovan 1' harvest 10.0; unpaid sale Ali Yılmaz 4.0 kg at 80.0 (debt 320.0); pay 320.0 leaves debt 0.0."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.record_payment('Ali Yılmaz', 320.0, D(2026, 9, 1))
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 0.0)

    def test_overpayment_refused_nothing_recorded(self):
        "record_payment refuses a payment above the debt: hive 'Kovan 1' harvest 10.0; unpaid sale Ali Yılmaz 4.0 kg at 80.0; pay 120.0; then pay 201.0 raises ValueError and debt stays 200.0."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.record_payment('Ali Yılmaz', 120.0, D(2026, 9, 1))
        with self.assertRaises(ValueError):
            s.record_payment('Ali Yılmaz', 201.0, D(2026, 9, 2))
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 200.0)

    def test_payment_zero_or_negative_refused(self):
        "record_payment raises ValueError for 0 and -5: hive 'Kovan 1' harvest 10.0; unpaid sale Ali Yılmaz 4.0 kg at 80.0 (debt 320.0); pay 0 and pay -5 are both refused."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        with self.assertRaises(ValueError):
            s.record_payment('Ali Yılmaz', 0, D(2026, 9, 1))
        with self.assertRaises(ValueError):
            s.record_payment('Ali Yılmaz', -5, D(2026, 9, 1))

    def test_payment_without_debt_refused(self):
        "record_payment('Veli Demir', 10.0, date) on a store with no sales raises ValueError because the buyer has no debt."
        s = Store(new_path())
        with self.assertRaises(ValueError):
            s.record_payment('Veli Demir', 10.0, D(2026, 9, 1))

    def test_debt_of_unknown_buyer_zero(self):
        '''debt for a buyer with no sales is 0.0.'''
        s = Store(new_path())
        self.assertAlmostEqual(s.debt('Nobody'), 0.0)

    def test_debts_lists_only_buyers_with_debt(self):
        "debts() lists only buyers with debt above 0: hive 'Kovan 1' harvest 20.0; unpaid sales Ali Yılmaz 4.0 kg at 80.0 and Veli Demir 1.0 kg at 50.0; Veli pays 50.0; result {'Ali Yılmaz': 320.0}."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 20.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.add_sale('Veli Demir', 1.0, 50.0, D(2026, 8, 11), False)
        s.record_payment('Veli Demir', 50.0, D(2026, 9, 1))
        self.assertEqual(s.debts(), {'Ali Yılmaz': 320.0})

    def test_several_word_buyer_debt(self):
        "Buyer 'Ali Yılmaz' works in sale, payment, debt: hive 'Kovan 1' harvest 10.0; unpaid sale 4.0 kg at 80.0; pay 100.0 leaves debt 220.0 and the name is a key of debts()."
        s = Store(new_path())
        s.add_hive('Kovan 1')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.record_payment('Ali Yılmaz', 100.0, D(2026, 9, 1))
        self.assertAlmostEqual(s.debt('Ali Yılmaz'), 220.0)
        self.assertIn('Ali Yılmaz', s.debts())

    def test_records_kept_after_reopen(self):
        '''Reopen: Kovan 1 maintained 2026-05-03 'queen check', Kovan 2; harvest 10.0; sale Ali Yılmaz 4.0 kg at 80.0 unpaid; pay 120.0; total 6.0, debt 200.0, idle(30, 2026-06-01) ['Kovan 2'].'''
        path = new_path()
        s = Store(path)
        s.add_hive('Kovan 1')
        s.add_hive('Kovan 2')
        s.add_maintenance(1, D(2026, 5, 3), 'queen check')
        s.add_harvest(1, 10.0, D(2026, 8, 1))
        s.add_sale('Ali Yılmaz', 4.0, 80.0, D(2026, 8, 10), False)
        s.record_payment('Ali Yılmaz', 120.0, D(2026, 9, 1))
        t = Store(path)
        self.assertAlmostEqual(t.honey_on_hand()['total'], 6.0)
        self.assertAlmostEqual(t.debt('Ali Yılmaz'), 200.0)
        self.assertEqual(t.hives_not_checked_since(30, D(2026, 6, 1)), ['Kovan 2'])


class ProgramTests(unittest.TestCase):
    def test_program_hives_kept_after_restart(self):
        '''add-hive registers hives Kovan 1 and Kovan 3; in a later start, hives shows both names.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 3'])
        run_program(self, 'apiary.py', args=['data.json', 'hives'], shows=['Kovan 1', 'Kovan 3'])

    def test_program_maintenance_kept(self):
        '''maintain adds the note queen check dated 2026-05-03 to hive 1; a later start of hives shows that date and note.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'maintain', '1', '2026-05-03', 'queen check'])
        run_program(self, 'apiary.py', args=['data.json', 'hives'], shows=['2026-05-03', 'queen check'])

    def test_program_idle_lists_never_maintained(self):
        '''idle 30 lists never-maintained Kovan 1 and Kovan 2; idle 100000 hides Kovan 2, maintained in 2000, and still shows Kovan 1.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 2'])
        run_program(self, 'apiary.py', args=['data.json', 'maintain', '2', '2000-01-01', 'temizlik'])
        run_program(self, 'apiary.py', args=['data.json', 'idle', '30'], shows=['Kovan 1', 'Kovan 2'])
        run_program(self, 'apiary.py', args=['data.json', 'idle', '100000'], shows=['Kovan 1'], hides=['Kovan 2'])

    def test_program_honey_kept(self):
        '''harvest 12.5 kg and 5 kg; honey shows Kovan 1: 12.50, Kovan 2: 5.00 and total: 17.50; a later start still shows total: 17.50.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 2'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '12.5', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '2', '5', '2026-08-02'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['Kovan 1: 12.50', 'Kovan 2: 5.00', 'total: 17.50'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['total: 17.50'])

    def test_program_sale_shows_honey_and_debt(self):
        '''sell Ali Yılmaz 4 kg at 80 unpaid: honey shows total: 6.00 and debts shows Ali Yılmaz: 320.00.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '10', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'sell', 'Ali Yılmaz', '4', '80', '2026-08-10', 'unpaid'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['total: 6.00'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], shows=['Ali Yılmaz: 320.00'])

    def test_program_payments_reduce_and_clear_debt(self):
        '''After an unpaid sale of 4 kg at 80, pay 120 gives debts Ali Yılmaz: 200.00; then pay 200 makes debts hide Ali Yılmaz.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '10', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'sell', 'Ali Yılmaz', '4', '80', '2026-08-10', 'unpaid'])
        run_program(self, 'apiary.py', args=['data.json', 'pay', 'Ali Yılmaz', '120', '2026-09-01'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], shows=['Ali Yılmaz: 200.00'])
        run_program(self, 'apiary.py', args=['data.json', 'pay', 'Ali Yılmaz', '200', '2026-09-02'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], hides=['Ali Yılmaz'])

    def test_program_paid_sale_no_debt(self):
        '''A paid sale of 2 kg to Veli Demir leaves honey total 8.00 and debts hides Veli Demir.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '10', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'sell', 'Veli Demir', '2', '50', '2026-08-10', 'paid'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['total: 8.00'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], hides=['Veli Demir'])

    def test_program_oversale_refused(self):
        '''Selling 12 kg with 10 kg on hand exits with code 2 and no Traceback; honey still shows total: 10.00 and debts hides the buyer.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '10', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'sell', 'Ali Yılmaz', '12', '80', '2026-08-10', 'unpaid'], exit_code=2, hides=['Traceback'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['total: 10.00'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], hides=['Ali Yılmaz'])

    def test_program_overpayment_refused(self):
        '''A payment of 400 above the debt 300.00 exits with code 2 and no Traceback; debts still shows Ali Yılmaz: 300.00.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '10', '2026-08-01'])
        run_program(self, 'apiary.py', args=['data.json', 'sell', 'Ali Yılmaz', '3', '100', '2026-08-10', 'unpaid'])
        run_program(self, 'apiary.py', args=['data.json', 'pay', 'Ali Yılmaz', '400', '2026-09-01'], exit_code=2, hides=['Traceback'])
        run_program(self, 'apiary.py', args=['data.json', 'debts'], shows=['Ali Yılmaz: 300.00'])

    def test_program_idle_negative_refused(self):
        '''idle with -1 days exits with code 2 and shows no Traceback.'''
        run_program(self, 'apiary.py', args=['data.json', 'idle', '-1'], exit_code=2, hides=['Traceback'])

    def test_program_unknown_hive_refused(self):
        '''maintain for the unknown hive 9 exits with code 2 and shows no Traceback.'''
        run_program(self, 'apiary.py', args=['data.json', 'maintain', '9', '2026-05-03', 'queen check'], exit_code=2, hides=['Traceback'])

    def test_program_blank_name_refused(self):
        '''add-hive with a name of only spaces exits with code 2 and shows no Traceback.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', '   '], exit_code=2, hides=['Traceback'])

    def test_program_zero_harvest_refused(self):
        '''harvest of 0 kg exits with code 2 and no Traceback; honey then shows total: 0.00.'''
        run_program(self, 'apiary.py', args=['data.json', 'add-hive', 'Kovan 1'])
        run_program(self, 'apiary.py', args=['data.json', 'harvest', '1', '0', '2026-08-01'], exit_code=2, hides=['Traceback'])
        run_program(self, 'apiary.py', args=['data.json', 'honey'], shows=['total: 0.00'])


if __name__ == '__main__':
    unittest.main()
