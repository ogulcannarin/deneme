import unittest
from datetime import date, timedelta
from pharmacy_stock import Pharmacy

TODAY = date(2026, 6, 1)
FAR = date(2027, 3, 1)
OLD = date(2026, 5, 31)


def day(n):
    return TODAY + timedelta(days=n)


def make():
    p = Pharmacy()
    p.add_stock('Parol', 'B1', FAR, 20, 5, 'paracetamol')
    return p


class DispenseTests(unittest.TestCase):
    def test_empty_patient_id_raises(self):
        '''Boş patient_id ile dispense ValueError verir ve stoktan hiçbir şey almaz.'''
        p = make()
        with self.assertRaises(ValueError):
            p.dispense('', 'Parol', 1, 1, TODAY)
        self.assertEqual(p.dispense('P1', 'Parol', 20, 1, TODAY), [('B1', FAR, 20)])

    def test_empty_medicine_raises(self):
        '''Boş ilaç adıyla dispense ValueError verir ve stoktan hiçbir şey almaz.'''
        p = make()
        with self.assertRaises(ValueError):
            p.dispense('P1', '', 1, 1, TODAY)
        self.assertEqual(p.dispense('P1', 'Parol', 20, 1, TODAY), [('B1', FAR, 20)])

    def test_dispense_returns_taken_batch(self):
        '''dispense, alınan (parti, son kullanma, miktar) listesini döndürür.'''
        p = make()
        self.assertEqual(p.dispense('P1', 'Parol', 7, 7, TODAY), [('B1', FAR, 7)])

    def test_dispense_reduces_stock(self):
        '''Dispense alınan miktarı stoktan düşer; kalmayan miktar aşılınca ValueError verilir.'''
        p = Pharmacy()
        p.add_stock('Parol', 'B1', FAR, 10, 5, 'paracetamol')
        p.dispense('P1', 'Parol', 4, 1, TODAY)
        self.assertEqual(p.dispense('P2', 'Parol', 6, 1, TODAY), [('B1', FAR, 6)])
        with self.assertRaises(ValueError):
            p.dispense('P3', 'Parol', 1, 1, TODAY)

    def test_nearest_expiry_taken_first(self):
        '''Dispense önce en yakın son kullanma tarihli partiden alır, sonra sıradakinden.'''
        p = Pharmacy()
        e1 = date(2026, 12, 1)
        e2 = date(2027, 12, 1)
        p.add_stock('Ilac', 'LATE', e2, 10, 1, 'x')
        p.add_stock('Ilac', 'EARLY', e1, 10, 1, 'x')
        self.assertEqual(p.dispense('P1', 'Ilac', 10, 1, TODAY), [('EARLY', e1, 10)])
        self.assertEqual(p.dispense('P2', 'Ilac', 10, 1, TODAY), [('LATE', e2, 10)])

    def test_partial_across_batches_in_expiry_order(self):
        '''Miktar birden çok partiye yayılırsa partiler son kullanma sırasıyla kısmen alınır.'''
        p = Pharmacy()
        e1 = date(2026, 12, 1)
        e2 = date(2027, 2, 1)
        e3 = date(2027, 12, 1)
        p.add_stock('Ilac', 'C', e3, 10, 1, 'x')
        p.add_stock('Ilac', 'A', e1, 4, 1, 'x')
        p.add_stock('Ilac', 'B', e2, 10, 1, 'x')
        self.assertEqual(p.dispense('P1', 'Ilac', 9, 1, TODAY), [('A', e1, 4), ('B', e2, 5)])
        self.assertEqual(p.dispense('P2', 'Ilac', 5, 1, TODAY), [('B', e2, 5)])

    def test_expired_batch_never_dispensed(self):
        '''Yalnızca süresi geçmiş stok varsa dispense ValueError verir ve süresi geçmiş parti kullanılmaz.'''
        p = Pharmacy()
        p.add_stock('Ilac', 'OLD', OLD, 5, 1, 'x')
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Ilac', 1, 1, TODAY)
        p.add_stock('Ilac', 'NEW', FAR, 5, 1, 'x')
        self.assertEqual(p.dispense('P2', 'Ilac', 5, 1, TODAY), [('NEW', FAR, 5)])

    def test_expired_batch_skipped_when_valid_exists(self):
        '''Süresi geçmiş parti atlanır; geçerli parti varsa ondan alınır.'''
        p = Pharmacy()
        p.add_stock('Ilac', 'OLD', OLD, 5, 1, 'x')
        p.add_stock('Ilac', 'NEW', FAR, 5, 1, 'x')
        self.assertEqual(p.dispense('P1', 'Ilac', 3, 1, TODAY), [('NEW', FAR, 3)])

    def test_expiry_today_still_valid(self):
        '''Son kullanma tarihi bugün olan parti hâlâ geçerlidir ve kullanılabilir.'''
        p = Pharmacy()
        p.add_stock('Ilac', 'T', TODAY, 2, 1, 'x')
        self.assertEqual(p.dispense('P1', 'Ilac', 2, 1, TODAY), [('T', TODAY, 2)])

    def test_insufficient_valid_stock_refused_nothing_taken(self):
        '''Geçerli stok miktarı karşılamazsa ValueError verilir ve hiçbir parti azalmaz.'''
        p = Pharmacy()
        a = date(2027, 1, 1)
        b = date(2027, 2, 1)
        p.add_stock('Ilac', 'A', a, 5, 1, 'x')
        p.add_stock('Ilac', 'B', b, 5, 1, 'x')
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Ilac', 11, 1, TODAY)
        self.assertEqual(p.dispense('P2', 'Ilac', 10, 1, TODAY), [('A', a, 5), ('B', b, 5)])

    def test_out_of_stock_refused_not_substituted(self):
        '''İlaç yoksa dispense ValueError verir; eşdeğer ilaç otomatik verilmez.'''
        p = make()
        p.add_stock('Parol2', 'B2', FAR, 50, 5, 'paracetamol')
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Parol', 25, 1, TODAY)
        self.assertEqual(p.dispense('P2', 'Parol2', 50, 1, TODAY), [('B2', FAR, 50)])


class SuggestTests(unittest.TestCase):
    def test_suggest_same_ingredient(self):
        '''suggest_equivalent aynı etken maddeli, stokta ve geçerli ilaçların adlarını ada göre sıralı liste olarak döndürür.'''
        p = make()
        p.add_stock('Parol2', 'B2', FAR, 50, 5, 'paracetamol')
        p.add_stock('Parol0', 'B0', FAR, 10, 5, 'paracetamol')
        p.add_stock('Other', 'O1', FAR, 10, 5, 'ibuprofen')
        self.assertEqual(p.suggest_equivalent('Parol', TODAY), ['Parol0', 'Parol2'])

    def test_suggest_excludes_other_ingredient(self):
        '''Farklı etken maddeli ilaçlar eşdeğer olarak önerilmez; uygun yoksa boş liste döner.'''
        p = make()
        p.add_stock('Other', 'O1', FAR, 10, 5, 'ibuprofen')
        self.assertEqual(p.suggest_equivalent('Parol', TODAY), [])

    def test_suggest_excludes_expired_only(self):
        '''Yalnızca süresi geçmiş stoku olan ilaç eşdeğer olarak önerilmez.'''
        p = make()
        p.add_stock('OldP', 'O', OLD, 10, 5, 'paracetamol')
        self.assertEqual(p.suggest_equivalent('Parol', TODAY), [])

    def test_suggest_excludes_empty_stock(self):
        '''Stoku tükenmiş (miktarı 0) eşdeğer ilaç önerilmez.'''
        p = make()
        p.add_stock('Parol3', 'B3', FAR, 2, 5, 'paracetamol')
        p.dispense('P9', 'Parol3', 2, 1, TODAY)
        self.assertEqual(p.suggest_equivalent('Parol', TODAY), [])

    def test_suggest_excludes_itself(self):
        "suggest_equivalent(name, today) returns a list of medicine names sharing the active ingredient, never including the queried name 'Parol' itself; e.g. ['Parol2'] when only Parol2 matches."
        p = make()
        p.add_stock('Parol2', 'B2', FAR, 50, 5, 'paracetamol')
        result = p.suggest_equivalent('Parol', TODAY)
        self.assertNotIn('Parol', result)
        self.assertEqual(result, ['Parol2'])


class RepeatTests(unittest.TestCase):
    def test_repeat_blocked_before_supply_runs_out(self):
        '''Önceki tedarik bitmeden aynı hastaya aynı ilaç için ikinci dispense ValueError verir.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 10, TODAY)
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Parol', 5, 10, day(9))

    def test_repeat_allowed_when_supply_runs_out(self):
        '''Önceki tedarik verilen gün sayısı kadar gün sonra (tam o gün) yeniden dispense yapılabilir.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 10, TODAY)
        self.assertEqual(p.dispense('P1', 'Parol', 5, 10, day(10)), [('B1', FAR, 5)])

    def test_days_supplied_is_the_block_length(self):
        '''Engel süresi verilen days_supplied kadardır: 3 günlük tedarikte 2. günde engel, 3. günde izin.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 3, TODAY)
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Parol', 5, 3, day(2))
        self.assertEqual(p.dispense('P1', 'Parol', 5, 3, day(3)), [('B1', FAR, 5)])

    def test_other_patient_not_blocked(self):
        '''Engel yalnızca aynı hasta ve aynı ilaç içindir; başka hasta engellenmez.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 10, TODAY)
        self.assertEqual(p.dispense('P2', 'Parol', 5, 10, TODAY), [('B1', FAR, 5)])

    def test_other_medicine_not_blocked(self):
        '''Engel yalnızca aynı ilaç içindir; aynı hastanın başka ilacı engellenmez.'''
        p = make()
        p.add_stock('Parol2', 'B2', FAR, 20, 5, 'paracetamol')
        p.dispense('P1', 'Parol', 5, 10, TODAY)
        self.assertEqual(p.dispense('P1', 'Parol2', 5, 10, TODAY), [('B2', FAR, 5)])

    def test_refused_repeat_takes_nothing(self):
        '''Engellenen tekrar dispense stoktan hiçbir şey almaz.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 10, TODAY)
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Parol', 5, 10, day(5))
        self.assertEqual(p.dispense('P2', 'Parol', 15, 1, TODAY), [('B1', FAR, 15)])

    def test_latest_dispense_governs(self):
        '''Engel, en son dispense'in days_supplied değerine göre hesaplanır.'''
        p = make()
        p.dispense('P1', 'Parol', 5, 5, TODAY)
        p.dispense('P1', 'Parol', 5, 5, day(5))
        with self.assertRaises(ValueError):
            p.dispense('P1', 'Parol', 5, 5, day(9))
        self.assertEqual(p.dispense('P1', 'Parol', 5, 5, day(10)), [('B1', FAR, 5)])


class OrderListTests(unittest.TestCase):
    def test_order_list_below_threshold(self):
        '''Kalan geçerli stok eşik değerinin altındaysa ilaç (ad, kalan) olarak sipariş listesine girer.'''
        p = make()
        p.dispense('P1', 'Parol', 16, 1, TODAY)
        self.assertEqual(p.order_list(TODAY), [('Parol', 4)])

    def test_order_list_at_threshold_not_listed(self):
        '''Kalan stok tam eşik deĞrine eşitse sipariş listesine girmez.'''
        p = make()
        p.dispense('P1', 'Parol', 15, 1, TODAY)
        self.assertEqual(p.order_list(TODAY), [])

    def test_order_list_sorted(self):
        '''order_list sonucu ilaç adına göre sıralıdır.'''
        p = make()
        p.add_stock('Able', 'A1', FAR, 10, 5, 'x')
        p.dispense('P1', 'Able', 8, 1, TODAY)
        p.dispense('P2', 'Parol', 16, 1, TODAY)
        self.assertEqual(p.order_list(TODAY), [('Able', 2), ('Parol', 4)])

    def test_order_list_counts_valid_only(self):
        '''Sipariş listesinde kalan miktar yalnızca geçerli (süresi geçmemiş) stoktur.'''
        p = Pharmacy()
        p.add_stock('Ilac', 'OLD', OLD, 10, 5, 'x')
        p.add_stock('Ilac', 'NEW', FAR, 5, 5, 'x')
        p.dispense('P1', 'Ilac', 1, 1, TODAY)
        self.assertEqual(p.order_list(TODAY), [('Ilac', 4)])

    def test_threshold_per_medicine(self):
        '''Eşik her ilaç için add_stock'ta verilir; ilaçlar kendi eşiğiyle değerlendirilir.'''
        p = make()
        p.add_stock('Parol2', 'B2', FAR, 50, 2, 'paracetamol')
        p.dispense('P1', 'Parol', 16, 1, TODAY)
        p.dispense('P2', 'Parol2', 46, 1, TODAY)
        self.assertEqual(p.order_list(TODAY), [('Parol', 4)])

    def test_order_list_empty_when_none_low(self):
        '''Eşik altında ilaç yoksa order_list boş liste döner.'''
        p = make()
        self.assertEqual(p.order_list(TODAY), [])
