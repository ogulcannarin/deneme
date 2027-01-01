import math
import unittest

from berth_plan import Berth, Ship, Planner


def make_berth(name='R1', length=300, depth=14, cap=1000):
    return Berth(name=name, length=length, depth=depth, crane_capacity=cap)


def make_ship(sid, arrival, cargo=0, length=200, depth=12):
    return Ship(ship_id=sid, length=length, required_depth=depth, cargo=cargo, arrival=arrival)


class BerthValidationTests(unittest.TestCase):
    def test_berth_zero_length_rejected(self):
        """Uzunluk 0 olan rıhtım ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Berth(name='R1', length=0, depth=14, crane_capacity=1000)

    def test_berth_zero_depth_rejected(self):
        """Derinlik 0 olan rıhtım ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Berth(name='R1', length=300, depth=0, crane_capacity=1000)

    def test_berth_zero_capacity_rejected(self):
        """Vinç kapasitesi 0 olan rıhtım ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Berth(name='R1', length=300, depth=14, crane_capacity=0)

    def test_berth_small_positive_values_accepted(self):
        """Pozitif ama çok küçük değerler kabul edilmeli ve yerleşim yapılabilmeli."""
        planner = Planner(berths=[Berth(name='R1', length=0.5, depth=0.5, crane_capacity=0.5)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 1, cargo=0.5, length=0.5, depth=0.5))
        self.assertEqual(entry['berth'], 'R1')


class ShipAndPlannerValidationTests(unittest.TestCase):
    def test_ship_negative_length_rejected(self):
        """Negatif uzunluklu gemi ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Ship(ship_id='A', length=-1, required_depth=5, cargo=10, arrival=1)

    def test_ship_negative_depth_rejected(self):
        """Negatif gerekli su derinliğine sahip gemi ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Ship(ship_id='A', length=100, required_depth=-1, cargo=10, arrival=1)

    def test_ship_negative_cargo_rejected(self):
        """Negatif yük miktarına sahip gemi ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Ship(ship_id='A', length=100, required_depth=5, cargo=-1, arrival=1)

    def test_ship_zero_cargo_accepted(self):
        "Yük miktarı 0 olan gemi kabul edilmeli; assign döndürdüğü sözlükte 'berth' anahtarı 'R1' olarak yerleşmeli."
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, cargo=0))
        self.assertEqual(entry['berth'], 'R1')

    def test_fee_negative_rejected(self):
        """Negatif bekleme ücreti oranı ValueError fırlatmalı."""
        with self.assertRaises(ValueError):
            Planner(berths=[make_berth()], fee_per_hour=-1)

    def test_fee_zero_accepted(self):
        "fee_per_hour=0 kabul edilmeli; update_arrival(ship_id, yeni_varış) sözlüğünde 'start' anahtarı bulunmalı ve waiting_fee(ship_id) 0 dönmeli."
        planner = Planner(berths=[make_berth()], fee_per_hour=0)
        planner.assign(make_ship('A', 3))
        self.assertEqual(planner.update_arrival('A', 1)['start'], 3)
        self.assertEqual(planner.waiting_fee('A'), 0)


class LengthAndDepthRuleTests(unittest.TestCase):
    def test_ship_placed_at_berth_long_enough(self):
        """Gemi, boyu gemi boyuna eşit veya büyük olan rıhtıma yerleşmeli (R1 kısa, R2 uygun)."""
        planner = Planner(berths=[make_berth('R1', length=200), make_berth('R2', length=300)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, length=250))
        self.assertEqual(entry['berth'], 'R2')

    def test_length_equal_to_berth_accepted(self):
        "Gemi boyu rıhtım boyuna tam eşitken assign sözlüğünde 'berth' anahtarı 'R1' olmalı (yerleşmeli)."
        planner = Planner(berths=[make_berth('R1', length=300)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, length=300))
        self.assertEqual(entry['berth'], 'R1')

    def test_no_berth_long_enough_is_unplaced(self):
        """Hiçbir rıhtım boyu yetmiyorsa gemi berth None ile yerleşmemiş işaretlenmeli."""
        planner = Planner(berths=[make_berth('R1', length=300)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, length=301))
        self.assertIsNone(entry['berth'])

    def test_ship_placed_at_deep_enough_berth(self):
        """Gemi, su derinliği gerekli derinliğe yeten rıhtıma yerleşmeli (R1 sığ, R2 uygun)."""
        planner = Planner(berths=[make_berth('R1', depth=10), make_berth('R2', depth=14)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, depth=12))
        self.assertEqual(entry['berth'], 'R2')

    def test_depth_equal_to_berth_accepted(self):
        "Gerekli derinlik rıhtım derinliğine tam eşitken assign sözlüğünde 'berth' anahtarı 'R1' olmalı (yerleşmeli)."
        planner = Planner(berths=[make_berth('R1', depth=14)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, depth=14))
        self.assertEqual(entry['berth'], 'R1')

    def test_no_berth_deep_enough_is_unplaced(self):
        """Hiçbir rıhtım derinliği yetmiyorsa gemi berth None ile yerleşmemiş işaretlenmeli."""
        planner = Planner(berths=[make_berth('R1', depth=14)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, depth=15))
        self.assertIsNone(entry['berth'])


class CraneCapacityTests(unittest.TestCase):
    def test_cargo_above_capacity_is_unplaced(self):
        """Tek başına yük kapasiteyi aşan gemi berth None ile yerleşmemiş işaretlenmeli."""
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, cargo=1001))
        self.assertIsNone(entry['berth'])

    def test_cargo_exactly_capacity_accepted(self):
        "Yük tam kapasiteye (1000 t) eşitken assign sözlüğünde 'berth' anahtarı 'R1' olmalı (yerleşmeli)."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, cargo=1000))
        self.assertEqual(entry['berth'], 'R1')

    def test_shared_capacity_refuses_second_ship(self):
        """Aynı rıhtım ve periyotta toplam yük (800+300=1100) kapasiteyi aşarsa ikinci gemi berth None olmalı."""
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 8, cargo=800))
        entry = planner.assign(make_ship('B', 8, cargo=300))
        self.assertIsNone(entry['berth'])

    def test_shared_capacity_exact_total_accepted(self):
        "Aynı periyotta toplam yük kapasiteye tam eşitken ikinci gemi için assign sözlüğünde 'berth' anahtarı 'R1' olmalı."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 8, cargo=700))
        entry = planner.assign(make_ship('B', 8, cargo=300))
        self.assertEqual(entry['berth'], 'R1')

    def test_period_is_one_hour_from_floor_of_start(self):
        "Periyot başlangıcın tam saat kısmıdır: 8.0 ve 8.99 aynı periyot, 9.0 farklı; 8.99'daki gemi için 'berth' None, 9.0'daki için 'R1' olmalı."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 8.0, cargo=800))
        second = planner.assign(make_ship('B', 8.99, cargo=300))
        self.assertIsNone(second['berth'])
        third = planner.assign(make_ship('C', 9.0, cargo=300))
        self.assertEqual(third['berth'], 'R1')

    def test_second_ship_moved_to_other_berth(self):
        """Birinci rıhtım dolduğunda ikinci gemi aynı periyotta diğer rıhtıma yerleşmeli."""
        planner = Planner(berths=[make_berth('R1', cap=1000), make_berth('R2', cap=1000)], fee_per_hour=1)
        first = planner.assign(make_ship('A', 8, cargo=800))
        second = planner.assign(make_ship('B', 8, cargo=300))
        self.assertIsNotNone(first['berth'])
        self.assertIsNotNone(second['berth'])
        self.assertNotEqual(first['berth'], second['berth'])

    def test_unplaced_ship_does_not_stop_others(self):
        "Yerleşemeyen gemi (assign sözlüğünde 'berth' None) sonrasında gelen gemi assign ile 'berth' anahtarında 'R1' almalı."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 8, cargo=800))
        planner.assign(make_ship('B', 8, cargo=300))
        third = planner.assign(make_ship('C', 9, cargo=100))
        self.assertEqual(third['berth'], 'R1')


class AssignResultTests(unittest.TestCase):
    def test_assign_returns_entry_fields(self):
        "assign, tam olarak 'ship_id', 'berth', 'arrival', 'start', 'unplaced' anahtarlı sözlük döndürmeli; yerleşen gemi için berth 'R1', unplaced False (bool) olmalı."
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8))
        self.assertEqual(entry['ship_id'], 'A')
        self.assertEqual(entry['berth'], 'R1')
        self.assertEqual(entry['arrival'], 8)
        self.assertEqual(entry['start'], 8)
        self.assertIs(entry['unplaced'], False)

    def test_unplaced_entry_is_marked(self):
        """Yerleşemeyen gemi için berth None ve unplaced True döndürülmeli, hata fırlatılmamalı."""
        planner = Planner(berths=[make_berth(length=100)], fee_per_hour=1)
        entry = planner.assign(make_ship('A', 8, length=200))
        self.assertIsNone(entry['berth'])
        self.assertIs(entry['unplaced'], True)

    def test_unplaced_ship_waiting_fee_is_zero(self):
        """Yerleşemeyen geminin bekleme ücreti 0 olmalı."""
        planner = Planner(berths=[make_berth(length=100)], fee_per_hour=2.5)
        planner.assign(make_ship('C', 10, length=200))
        self.assertEqual(planner.waiting_fee('C'), 0)


class ArrivalUpdateTests(unittest.TestCase):
    def test_late_arrival_updates_entry(self):
        """Geç gelen gemide plan girdisi yeni varış saatine (7) güncellenmeli: arrival ve start 7 olmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        planner.assign(make_ship('A', 5))
        entry = planner.update_arrival('A', 7)
        self.assertEqual(entry['arrival'], 7)
        self.assertEqual(entry['start'], 7)

    def test_early_arrival_updates_entry_arrival(self):
        """Erken gelen gemide plan girdisinin arrival alanı yeni varış saatine (3) güncellenmeli."""
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        planner.assign(make_ship('A', 5))
        entry = planner.update_arrival('A', 3)
        self.assertEqual(entry['arrival'], 3)

    def test_early_arrival_keeps_planned_berth_start(self):
        """Erken gelen gemi planlanan rıhtım başlangıcını (5) korumalı; start 5 kalmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        planner.assign(make_ship('A', 5))
        entry = planner.update_arrival('A', 3)
        self.assertEqual(entry['start'], 5)

    def test_update_to_same_time_keeps_start(self):
        """Varış saati değişmezse start aynı kalmalı ve bekleme 0 olmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5))
        entry = planner.update_arrival('A', 5)
        self.assertEqual(entry['start'], 5)
        self.assertEqual(planner.waiting_fee('A'), 0)

    def test_update_unknown_ship_raises_keyerror(self):
        """Planda olmayan gemi için update_arrival KeyError fırlatmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        with self.assertRaises(KeyError):
            planner.update_arrival('X', 3)

    def test_late_update_into_full_period_raises(self):
        """Geç varış yeni periyotta kapasiteyi aşarsa (800+300) ValueError fırlatmalı."""
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5, cargo=800))
        planner.assign(make_ship('B', 3, cargo=300))
        with self.assertRaises(ValueError):
            planner.update_arrival('B', 5)

    def test_failed_update_leaves_entry_unchanged(self):
        """Başarısız güncellemeden sonra gemi eski planda kalmalı; bekleme ücreti değişmemeli (0)."""
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5, cargo=800))
        planner.assign(make_ship('B', 3, cargo=300))
        with self.assertRaises(ValueError):
            planner.update_arrival('B', 5)
        self.assertEqual(planner.waiting_fee('B'), 0)

    def test_update_frees_old_period_capacity(self):
        "update_arrival('A', 7) sonrası eski periyot kapasitesi serbest kalmalı; sonra 5. saate gelen 300 t gemi assign sözlüğünde 'berth' 'R1' almalı (önce None idi)."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 5, cargo=800))
        blocked = planner.assign(make_ship('B', 5, cargo=300))
        self.assertIsNone(blocked['berth'])
        planner.update_arrival('A', 7)
        second = planner.assign(make_ship('B2', 5, cargo=300))
        self.assertEqual(second['berth'], 'R1')

    def test_own_cargo_not_counted_twice(self):
        "800 t yüklü 'A' gemisini update_arrival('A', 6) ile güncellemek hata vermemeli ve dönen sözlükte 'start' anahtarı 6 olmalı."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 5, cargo=800))
        entry = planner.update_arrival('A', 6)
        self.assertEqual(entry['start'], 6)

    def test_late_update_to_period_with_room_accepted(self):
        "update_arrival('A', 7) geç varışı kabul etmeli ve dönen sözlükte 'start' anahtarı 7 olmalı (A 5 saatinden 7'ye taşınır)."
        planner = Planner(berths=[make_berth(cap=1000)], fee_per_hour=1)
        planner.assign(make_ship('A', 5, cargo=800))
        planner.assign(make_ship('B', 6, cargo=300))
        entry = planner.update_arrival('A', 7)
        self.assertEqual(entry['start'], 7)


class WaitingFeeTests(unittest.TestCase):
    def test_early_arrival_waiting_fee(self):
        """Erken gelen gemi (5 planlı, 3'te geldi) 2 saat bekler; ücret 2 * 2.5 = 5.0 olmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5))
        planner.update_arrival('A', 3)
        self.assertAlmostEqual(planner.waiting_fee('A'), 5.0)

    def test_on_arrival_berth_pays_nothing(self):
        """Gemi geldiği anda yerleşirse bekleme ücreti 0 olmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5))
        self.assertEqual(planner.waiting_fee('A'), 0)

    def test_late_arrival_pays_nothing(self):
        """Geç gelen gemi geldiği anda yerleşir; bekleme ücreti 0 olmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=2.5)
        planner.assign(make_ship('A', 5))
        planner.update_arrival('A', 7)
        self.assertEqual(planner.waiting_fee('A'), 0)

    def test_waiting_fee_multiplies_rate(self):
        """Bekleme ücreti, bekleme saati (5-2=3) ile tek sabit oranın (3) çarpımı olmalı: 9.0."""
        planner = Planner(berths=[make_berth()], fee_per_hour=3)
        planner.assign(make_ship('A', 5))
        planner.update_arrival('A', 2)
        self.assertAlmostEqual(planner.waiting_fee('A'), 9.0)

    def test_same_rate_for_every_ship(self):
        """Tek sabit oran tüm gemilere uygulanmalı: iki gemi 1 saat beklerse ikisi de 4.0 öder."""
        planner = Planner(berths=[make_berth('R1'), make_berth('R2')], fee_per_hour=4)
        planner.assign(make_ship('A', 5, length=100))
        planner.assign(make_ship('B', 5, length=100))
        planner.update_arrival('A', 4)
        planner.update_arrival('B', 4)
        self.assertAlmostEqual(planner.waiting_fee('A'), 4.0)
        self.assertAlmostEqual(planner.waiting_fee('B'), 4.0)

    def test_waiting_fee_unknown_ship_raises_keyerror(self):
        """Planda olmayan gemi için waiting_fee KeyError fırlatmalı."""
        planner = Planner(berths=[make_berth()], fee_per_hour=1)
        with self.assertRaises(KeyError):
            planner.waiting_fee('X')


class PlacementRuleAfterUpdateTests(unittest.TestCase):
    def test_updated_ship_still_on_fitting_berth(self):
        """update_arrival sözlüğünde 'berth' ve 'start' anahtarları olmalı; güncelleme sonrası gemi boy/derinlik kurallarına uyan R2'de kalır, start 6."""
        planner = Planner(berths=[make_berth('R1', length=200), make_berth('R2', length=300)], fee_per_hour=1)
        planner.assign(make_ship('A', 5, length=250))
        entry = planner.update_arrival('A', 6)
        self.assertEqual(entry['berth'], 'R2')
        self.assertEqual(entry['start'], 6)


