import unittest
from datetime import date

from milk_cooperative import Cooperative

BASE = 2.0
REF = 4.0
MIN_FAT = 3.0


def make():
    return Cooperative(tank_capacities={"A": 2000.0, "B": 1000.0}, base_price_per_liter=BASE, reference_fat_percent=REF, minimum_fat_percent=MIN_FAT)


class DeliveryRecordTests(unittest.TestCase):
    def test_delivery_stores_fields(self):
        'record_delivery(producer_id, day, tank, liters, fat_percent) kaydedilen teslimatın producer_id, day, tank, liters, fat_percent alanlarını döndürür; stored_amount(tank) eklenen litre kadar artar.'
        c = make()
        d = c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 4.0)
        self.assertEqual(d.producer_id, "P1")
        self.assertEqual(d.day, date(2024, 1, 5))
        self.assertEqual(d.tank, "A")
        self.assertEqual(d.liters, 100.0)
        self.assertEqual(d.fat_percent, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 100.0)

    def test_price_formula_full_fat(self):
        """100 litre, yağ oranı 4.0, taban fiyat 2.0, referans yağ 4.0 ise fiyat 200.0 olur."""
        c = make()
        d = c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 4.0)
        self.assertAlmostEqual(d.price, 200.0)
        self.assertAlmostEqual(c.price_for(100.0, 4.0), 200.0)

    def test_price_lower_fat_factor(self):
        """100 litre, yağ oranı 3.0 ise fiyat taban fiyat * 3.0/4.0 * litre = 150.0 olur."""
        c = make()
        self.assertAlmostEqual(c.price_for(100.0, 3.0), 150.0)

    def test_price_proportional_to_liters(self):
        """Litre miktarı yarıya inince fiyat yarıya iner: 50 litre, yağ 4.0 ise fiyat 100.0 olur (litre birimi)."""
        c = make()
        self.assertAlmostEqual(c.price_for(50.0, 4.0), 100.0)

    def test_recorded_price_equals_price_for(self):
        """Kaydedilen teslimatın fiyatı price_for ile hesaplanan fiyata eşittir."""
        c = make()
        d = c.record_delivery("P1", date(2024, 1, 5), "A", 80.0, 3.5)
        self.assertAlmostEqual(d.price, c.price_for(80.0, 3.5))

    def test_fat_below_minimum_rejected(self):
        """Yağ oranı 2.99 (minimumun altı) ise record_delivery ValueError verir."""
        c = make()
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 2.99)

    def test_fat_at_minimum_accepted(self):
        'Yağ oranı tam minimum 3.0 ise record_delivery teslimatı kabul eder (sınır dahil); price 150.0 olur ve stored_amount(tank) litre kadar artar.'
        c = make()
        d = c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 3.0)
        self.assertAlmostEqual(d.price, 150.0)
        self.assertAlmostEqual(c.stored_amount("A"), 100.0)

    def test_price_for_below_minimum_rejected(self):
        """Minimumun altındaki yağ oranı için price_for ValueError verir."""
        c = make()
        with self.assertRaises(ValueError):
            c.price_for(100.0, 2.5)

    def test_rejected_low_fat_not_stored(self):
        'Reddedilen düşük yağlı süt: record_delivery ValueError verir, stored_amount(tank) değişmez ve monthly_payments(year, month) boş {} döndürür.'
        c = make()
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 2.0)
        self.assertAlmostEqual(c.stored_amount("A"), 0.0)
        self.assertEqual(c.monthly_payments(2024, 1), {})

    def test_monthly_excludes_rejected_low_fat(self):
        """Düşük yağlı teslimat ValueError verir ve kaydedilmez; monthly_payments(year, month) anahtarı üretici kimliği \"P1\" olan, değeri float bir sözlük döndürür."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "A", 100.0, 4.0)
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 6), "A", 100.0, 1.0)
        payments = c.monthly_payments(2024, 1)
        self.assertAlmostEqual(payments["P1"], 200.0)

    def test_zero_liters_rejected(self):
        """0 litre teslimat ValueError verir."""
        c = make()
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 5), "A", 0.0, 4.0)

    def test_negative_liters_rejected(self):
        """Negatif litre teslimat ValueError verir."""
        c = make()
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 5), "A", -1.0, 4.0)

    def test_small_positive_liters_accepted(self):
        'Pozitif küçük miktar (0.5 litre) record_delivery ile kabul edilir ve stored_amount(tank) 0.5 olur.'
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "A", 0.5, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 0.5)


class TankCapacityTests(unittest.TestCase):
    def test_capacity_exact_fill_accepted(self):
        """Kapasite 2000 litre olan tanka tam 2000 litre (1000 + 1000) kabul edilir."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "A", 1000.0, 4.0)
        c.record_delivery("P2", date(2024, 1, 5), "A", 1000.0, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 2000.0)

    def test_capacity_one_liter_over_rejected(self):
        """Dolu tanka 1 litre daha eklemek ValueError verir ve bütün teslimat reddedilir."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "A", 2000.0, 4.0)
        with self.assertRaises(ValueError):
            c.record_delivery("P2", date(2024, 1, 5), "A", 1.0, 4.0)

    def test_capacity_rejection_keeps_stored_amount(self):
        """Kapasiteyi aşan teslimat reddedilir; tankta kısmi bir miktar saklanmaz, miktar değişmez."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "A", 1500.0, 4.0)
        with self.assertRaises(ValueError):
            c.record_delivery("P2", date(2024, 1, 5), "A", 600.0, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 1500.0)
        self.assertEqual(c.monthly_payments(2024, 1), {"P1": 1500.0 * BASE * 4.0 / REF})

    def test_capacity_is_per_tank(self):
        """Her tankın kapasitesi ayrıdır: B tankı dolu olsa da A tankına teslimat kabul edilir."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 5), "B", 1000.0, 4.0)
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 5), "B", 1.0, 4.0)
        c.record_delivery("P1", date(2024, 1, 5), "A", 500.0, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 500.0)
        self.assertAlmostEqual(c.stored_amount("B"), 1000.0)

    def test_capacity_not_freed_without_empty(self):
        """Tank boşaltılmadan 2000 litre doldurulduktan sonra 500 litre daha ValueError verir."""
        c = make()
        for day in (5, 6, 7, 8):
            c.record_delivery("P1", date(2024, 1, day), "A", 500.0, 4.0)
        with self.assertRaises(ValueError):
            c.record_delivery("P1", date(2024, 1, 9), "A", 500.0, 4.0)

    def test_empty_tank_frees_capacity_example(self):
        """2000 litrelik tankta Pzt, Sal, Çar 500'er litre; Çarşamba boşaltılınca Perşembe 500 litre kabul edilir."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 1), "A", 500.0, 4.0)
        c.record_delivery("P1", date(2024, 1, 2), "A", 500.0, 4.0)
        c.record_delivery("P1", date(2024, 1, 3), "A", 500.0, 4.0)
        c.empty_tank("A")
        c.record_delivery("P1", date(2024, 1, 4), "A", 500.0, 4.0)
        self.assertAlmostEqual(c.stored_amount("A"), 500.0)

    def test_empty_tank_sets_stored_to_zero(self):
        """empty_tank(tank) çağrısından sonra stored_amount(tank) 0.0 olur."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 1), "A", 700.0, 4.0)
        c.empty_tank("A")
        self.assertAlmostEqual(c.stored_amount("A"), 0.0)

    def test_empty_tank_keeps_payments(self):
        'empty_tank(tank) çağrısı, o tanka önce kaydedilmiş teslimatların monthly_payments(year, month) sonucundaki "P1" ödemesini değiştirmez.'
        c = make()
        c.record_delivery("P1", date(2024, 1, 1), "A", 100.0, 4.0)
        c.empty_tank("A")
        self.assertAlmostEqual(c.monthly_payments(2024, 1)["P1"], 200.0)


class MonthlyPaymentTests(unittest.TestCase):
    def test_monthly_sums_per_producer(self):
        """monthly_payments(year, month) sözlüğü, üretici kimliği \"P1\" ve \"P2\" anahtarlarıyla her üreticinin o ayki kabul edilen teslimat ödemelerinin toplamını float olarak döndürür."""
        c = make()
        c.record_delivery("P1", date(2024, 3, 1), "A", 100.0, 4.0)
        c.record_delivery("P1", date(2024, 3, 2), "A", 50.0, 4.0)
        c.record_delivery("P2", date(2024, 3, 2), "B", 100.0, 3.0)
        payments = c.monthly_payments(2024, 3)
        self.assertAlmostEqual(payments["P1"], 300.0)
        self.assertAlmostEqual(payments["P2"], 150.0)

    def test_monthly_excludes_other_months(self):
        """monthly_payments(2024, 1) sonucundaki \"P1\" ödemesi yalnızca Ocak teslimatlarını içerir; başka aylardaki teslimatlar dahil edilmez."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 10), "A", 100.0, 4.0)
        c.record_delivery("P1", date(2024, 2, 10), "A", 100.0, 4.0)
        self.assertAlmostEqual(c.monthly_payments(2024, 1)["P1"], 200.0)

    def test_monthly_month_range(self):
        """monthly_payments(year, month) month 1 ve 12 için sözlük döndürür; month 0 ve 13 için ValueError fırlatır; anahtar \"P1\" ve değer float'tır."""
        c = make()
        c.record_delivery("P1", date(2024, 1, 10), "A", 100.0, 4.0)
        c.record_delivery("P1", date(2024, 12, 10), "A", 100.0, 4.0)
        self.assertAlmostEqual(c.monthly_payments(2024, 1)["P1"], 200.0)
        self.assertAlmostEqual(c.monthly_payments(2024, 12)["P1"], 200.0)
        with self.assertRaises(ValueError):
            c.monthly_payments(2024, 0)
        with self.assertRaises(ValueError):
            c.monthly_payments(2024, 13)

    def test_monthly_empty_month(self):
        'monthly_payments(year, month) teslimatı olmayan ay (2024, 5) için boş sözlük {} döndürür.'
        c = make()
        self.assertEqual(c.monthly_payments(2024, 5), {})

    def test_monthly_total_uses_prices(self):
        """monthly_payments(year, month) sözlüğünde \"P1\" anahtarının değeri, her teslimatın litre × (base_price × fat_percent / referans yağ oranı) fiyatlarının toplamıdır."""
        c = make()
        c.record_delivery("P1", date(2024, 4, 1), "A", 100.0, 4.0)
        c.record_delivery("P1", date(2024, 4, 2), "A", 100.0, 3.0)
        self.assertAlmostEqual(c.monthly_payments(2024, 4)["P1"], 350.0)


if __name__ == "__main__":
    unittest.main()
