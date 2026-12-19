import unittest
from garage import Garage, GarageFull


def fee_for(kind, d):
    g = Garage([{'small': 1, 'medium': 1, 'large': 1}])
    g.park('P1', kind, 0)
    return g.leave('P1', d)


class LevelTests(unittest.TestCase):
    def test_levels_numbered_from_zero(self):
        'Katlar 0dan numaralanir: free(0, ...) ilk kata, free(1, ...) ikinci kata aittir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}, {'small': 0, 'medium': 0, 'large': 2}])
        self.assertEqual(g.free(0, 'large'), 1)
        self.assertEqual(g.free(1, 'large'), 2)

    def test_unknown_size_in_levels_raises(self):
        'Bilinmeyen boyut adi (xl) icin Garage ValueError firlatir.'
        with self.assertRaises(ValueError):
            Garage([{'small': 0, 'medium': 0, 'large': 0, 'xl': 1}])

    def test_negative_count_raises(self):
        'Negatif yer sayisi (-1) icin Garage ValueError firlatir.'
        with self.assertRaises(ValueError):
            Garage([{'small': -1, 'medium': 0, 'large': 0}])

    def test_zero_count_accepted(self):
        'Yer sayisi 0 kabul edilir ve free bu boyut icin 0 dondurur.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        self.assertEqual(g.free(0, 'small'), 0)
        self.assertEqual(g.free(0, 'large'), 1)


class PlacementTests(unittest.TestCase):
    def test_motorcycle_takes_smallest_space_first(self):
        'Motosiklet once en kucuk bos yere (small) park edilir ve (0, small) doner.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 1}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'small'))

    def test_motorcycle_uses_medium_and_large_when_small_full(self):
        'Small dolu iken motosiklet medium, o da dolu iken large yere park edilir.'
        g = Garage([{'small': 0, 'medium': 1, 'large': 0}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'medium'))
        h = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        self.assertEqual(h.park('M1', 'motorcycle', 0), (0, 'large'))

    def test_car_never_takes_small(self):
        'Araba small yere park edilemez; yalniz small bos varsa GarageFull firlatir.'
        g = Garage([{'small': 5, 'medium': 0, 'large': 0}])
        with self.assertRaises(GarageFull):
            g.park('C1', 'car', 0)

    def test_car_takes_large_when_medium_full(self):
        'Araba medium dolu iken large yere park edilir ve (0, large) doner.'
        g = Garage([{'small': 3, 'medium': 0, 'large': 1}])
        self.assertEqual(g.park('C1', 'car', 0), (0, 'large'))

    def test_van_only_large(self):
        'Van yalniz large yere park edilir; medium ve small bos olsa da yer yoksa GarageFull.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 0}])
        with self.assertRaises(GarageFull):
            g.park('V1', 'van', 0)
        h = Garage([{'small': 1, 'medium': 1, 'large': 1}])
        self.assertEqual(h.park('V1', 'van', 0), (0, 'large'))

    def test_lowest_level_first(self):
        'Once en dusuk numarali kat dolana kadar park sonraki kata gitmez: ilk iki motosiklet (0, small) ve (1, small).'
        g = Garage([{'small': 1, 'medium': 0, 'large': 0}, {'small': 1, 'medium': 0, 'large': 0}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'small'))
        self.assertEqual(g.park('M2', 'motorcycle', 0), (1, 'small'))

    def test_lowest_level_wins_over_smaller_size(self):
        'Kat 0da yalniz large varsa, kat 1de small bos olsa bile motosiklet (0, large) alir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}, {'small': 1, 'medium': 1, 'large': 1}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'large'))

    def test_smallest_fitting_size_on_level(self):
        'Ayni katta motosiklet ve araba en kucuk sigan bos boyutu (medium) secer.'
        g = Garage([{'small': 0, 'medium': 1, 'large': 1}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'medium'))
        h = Garage([{'small': 0, 'medium': 1, 'large': 1}])
        self.assertEqual(h.park('C1', 'car', 0), (0, 'medium'))

    def test_motorcycle_sequence_fills_in_order(self):
        'Uc motosiklet sirayla (0, small), (0, medium), (1, large) yerlerine girer; dorduncusu GarageFull.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 0}, {'small': 0, 'medium': 0, 'large': 1}])
        self.assertEqual(g.park('M1', 'motorcycle', 0), (0, 'small'))
        self.assertEqual(g.park('M2', 'motorcycle', 0), (0, 'medium'))
        self.assertEqual(g.park('M3', 'motorcycle', 0), (1, 'large'))
        with self.assertRaises(GarageFull):
            g.park('M4', 'motorcycle', 0)

    def test_park_returns_tuple_and_occupies_space(self):
        'park (kat, boyut) tuple doner ve o yeri doldurur: free bir azalir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        self.assertEqual(g.park('V1', 'van', 0), (0, 'large'))
        self.assertEqual(g.free(0, 'large'), 0)

    def test_duplicate_plate_raises(self):
        'Icerideki bir plaka ile park cagrisi ValueError firlatir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 2}])
        g.park('C1', 'car', 0)
        with self.assertRaises(ValueError):
            g.park('C1', 'car', 5)

    def test_unknown_kind_raises(self):
        'Bilinmeyen arac turu (bus) icin park ValueError firlatir.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 1}])
        with self.assertRaises(ValueError):
            g.park('B1', 'bus', 0)

    def test_no_suitable_space_raises_garage_full(self):
        'Uygun bos yer kalmayinca park GarageFull firlatir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 0)
        with self.assertRaises(GarageFull):
            g.park('V2', 'van', 0)

    def test_empty_garage_raises_garage_full(self):
        'Hic kati olmayan otopark icin arac park GarageFull firlatir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 0}])
        with self.assertRaises(GarageFull):
            g.park('C1', 'car', 0)

    def test_garage_full_is_exception_subclass(self):
        'GarageFull bir Exception alt sinifidir ve Exception ya da BaseException degildir.'
        self.assertTrue(issubclass(GarageFull, Exception))
        self.assertNotIn(GarageFull, (Exception, BaseException))


class LeaveWhereFreeTests(unittest.TestCase):
    def test_where_returns_location_then_none(self):
        'where park sonrasi (kat, boyut) doner, cikistan sonra None doner.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 0)
        self.assertEqual(g.where('V1'), (0, 'large'))
        g.leave('V1', 0)
        self.assertIsNone(g.where('V1'))

    def test_where_unknown_plate_is_none(self):
        'Hic park edilmemis plaka icin where None doner.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 1}])
        self.assertIsNone(g.where('X9'))

    def test_leave_frees_space(self):
        'leave yeri bosaltir: free o boyut icin tekrar 1 olur.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 0)
        g.leave('V1', 30)
        self.assertEqual(g.free(0, 'large'), 1)

    def test_plate_can_park_again_after_leave(self):
        'Cikis yapan plaka tekrar park edilebilir ve yeni yere girer.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 0)
        g.leave('V1', 10)
        self.assertEqual(g.park('V1', 'van', 20), (0, 'large'))

    def test_leave_unknown_plate_keyerror(self):
        'Iceride olmayan plaka icin leave KeyError firlatir.'
        g = Garage([{'small': 1, 'medium': 1, 'large': 1}])
        with self.assertRaises(KeyError):
            g.leave('NONE', 10)

    def test_leave_before_entry_raises_and_keeps_vehicle(self):
        'Cikis dakikasi giris dakikasindan kucukse ValueError; arac iceride kalir ve yer dolu kalir.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 100)
        with self.assertRaises(ValueError):
            g.leave('V1', 99)
        self.assertEqual(g.where('V1'), (0, 'large'))
        self.assertEqual(g.free(0, 'large'), 0)

    def test_leave_at_entry_minute_allowed(self):
        'Cikis dakikasi giris dakikasina esitse kabul edilir ve ucret 0 olur.'
        g = Garage([{'small': 0, 'medium': 0, 'large': 1}])
        g.park('V1', 'van', 50)
        self.assertEqual(g.leave('V1', 50), 0)

    def test_free_counts_per_level_and_size(self):
        'free her kat ve boyut icin bos yer sayisini verir; park bir azaltir.'
        g = Garage([{'small': 2, 'medium': 1, 'large': 0}, {'small': 0, 'medium': 3, 'large': 4}])
        self.assertEqual(g.free(0, 'small'), 2)
        self.assertEqual(g.free(1, 'large'), 4)
        g.park('M1', 'motorcycle', 0)
        self.assertEqual(g.free(0, 'small'), 1)


class FeeTests(unittest.TestCase):
    def test_no_charge_up_to_15_minutes(self):
        'Sure 0 ve 15 dakika arasinda (15 dahil) ucret 0 kurustur.'
        self.assertEqual(fee_for('car', 0), 0)
        self.assertEqual(fee_for('car', 15), 0)

    def test_charged_from_16_minutes(self):
        'Sure 16 dakika olunca ucret alinir: car 200, motorcycle 100, van 350 kurus.'
        self.assertEqual(fee_for('car', 16), 200)
        self.assertEqual(fee_for('motorcycle', 16), 100)
        self.assertEqual(fee_for('van', 16), 350)

    def test_hourly_rates_by_kind(self):
        'Tam bir saatlik sure icin saatlik ucret: motorcycle 100, car 200, van 350 kurus.'
        self.assertEqual(fee_for('motorcycle', 60), 100)
        self.assertEqual(fee_for('car', 60), 200)
        self.assertEqual(fee_for('van', 60), 350)

    def test_started_hour_counts_fully(self):
        'Baslamis her saat tam sayilir: car 61 dk 400, car 120 dk 400, car 121 dk 600, van 61 dk 700.'
        self.assertEqual(fee_for('car', 61), 400)
        self.assertEqual(fee_for('car', 120), 400)
        self.assertEqual(fee_for('car', 121), 600)
        self.assertEqual(fee_for('van', 61), 700)

    def test_worked_example_car_61_minutes(self):
        'Ornek: araba 61 dakika icin ucret 400 kurustur.'
        self.assertEqual(fee_for('car', 61), 400)

    def test_worked_example_motorcycle_25_hours(self):
        'Ornek: motosiklet 25 saat (1500 dk) icin ucret 2100 kurustur.'
        self.assertEqual(fee_for('motorcycle', 1500), 2100)

    def test_worked_example_car_23_hours(self):
        'Ornek: araba 23 saat (1380 dk) icin ucret 2000 kurustur.'
        self.assertEqual(fee_for('car', 1380), 2000)

    def test_daily_cap_one_day(self):
        'Tam bir gun (1440 dk) icin gunluk tavan 2000 kurus: car, van ve motorcycle icin de 2000.'
        self.assertEqual(fee_for('car', 1440), 2000)
        self.assertEqual(fee_for('van', 1440), 2000)
        self.assertEqual(fee_for('motorcycle', 1440), 2000)

    def test_day_plus_remainder(self):
        'Bir gun artı kalan: car 1441 dk 2200, van 1500 dk 2350 kurus.'
        self.assertEqual(fee_for('car', 1441), 2200)
        self.assertEqual(fee_for('van', 1500), 2350)

    def test_remainder_capped_at_2000(self):
        'Kalan sure icin ucret 2000 kurusu asamaz: van 1380 dk icin 2000.'
        self.assertEqual(fee_for('van', 1380), 2000)

    def test_multi_day(self):
        'Birden fazla gun: van 4320 dk 6000, motorcycle 2880 dk 4000 kurus.'
        self.assertEqual(fee_for('van', 4320), 6000)
        self.assertEqual(fee_for('motorcycle', 2880), 4000)
