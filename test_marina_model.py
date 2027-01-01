import unittest
import uuid
from datetime import date
from marina_model import Berth, Boat, Stay, Marina
from billing import bill
from program_runner import run_program


def _path():
    return '/tmp/marina_test_' + uuid.uuid4().hex + '.json'


def _d(day):
    return date(2026, 6, day)


def _basic():
    m = Marina()
    m.add_berth(Berth('A1', 12.0))
    m.add_boat(Boat('Deniz', 10.0, 'Ali Yılmaz', '0555 000 00 00'))
    return m


class BerthBoatTests(unittest.TestCase):
    def test_berth_keeps_number_and_max_length(self):
        '''Berth('A1', 12.0) numarayı 'A1' ve en fazla boyu 12.0 olarak tutar.'''
        b = Berth('A1', 12.0)
        self.assertEqual(b.number, 'A1')
        self.assertEqual(b.max_length, 12.0)

    def test_berth_rejects_zero_or_negative_length(self):
        '''Yerin en fazla boyu 0 veya negatifse ValueError verilir; 0.5 kabul edilir.'''
        with self.assertRaises(ValueError):
            Berth('A1', 0)
        with self.assertRaises(ValueError):
            Berth('A1', -2.0)
        self.assertEqual(Berth('A2', 0.5).max_length, 0.5)

    def test_boat_keeps_name_length_owner_contact(self):
        '''Boat('Deniz', 9.5, 'Ali Yılmaz', '0555 000 00 00') adı, boyu, sahibini ve iletişimini tutar.'''
        b = Boat('Deniz', 9.5, 'Ali Yılmaz', '0555 000 00 00')
        self.assertEqual(b.name, 'Deniz')
        self.assertEqual(b.length, 9.5)
        self.assertEqual(b.owner, 'Ali Yılmaz')
        self.assertEqual(b.contact, '0555 000 00 00')

    def test_boat_rejects_zero_or_negative_length(self):
        '''Teknenin boyu 0 veya negatifse ValueError verilir.'''
        with self.assertRaises(ValueError):
            Boat('Deniz', 0, 'Ali', '1')
        with self.assertRaises(ValueError):
            Boat('Deniz', -3.0, 'Ali', '1')


class CheckInTests(unittest.TestCase):
    def test_check_in_records_stay(self):
        "check_in('Deniz','A1',arrival,departure) returns a stay with fields boat_name, berth_number, arrival, departure equal to the inputs, and appends it to marina.stays (e.g. boat 'Deniz', berth 'A1')."
        m = _basic()
        s = m.check_in('Deniz', 'A1', _d(1), _d(4))
        self.assertEqual(s.boat_name, 'Deniz')
        self.assertEqual(s.berth_number, 'A1')
        self.assertEqual(s.arrival, _d(1))
        self.assertEqual(s.departure, _d(4))
        self.assertEqual(len(m.stays), 1)
        self.assertIs(m.stays[0], s)

    def test_check_in_accepts_boat_equal_to_max_length(self):
        "Berth 'A1' with max length 10.0 and boat 'Deniz' of length 10.0 is accepted by check_in, which returns a stay whose berth_number is 'A1' (boat length equal to max is allowed)."
        m = Marina()
        m.add_berth(Berth('A1', 10.0))
        m.add_boat(Boat('Deniz', 10.0, 'Ali', '1'))
        s = m.check_in('Deniz', 'A1', _d(1), _d(4))
        self.assertEqual(s.berth_number, 'A1')

    def test_check_in_refuses_boat_longer_than_berth(self):
        '''Tekne boyu yerin en fazla boyundan uzunsa ValueError verilir ve konaklama kaydedilmez.'''
        m = Marina()
        m.add_berth(Berth('A1', 9.0))
        m.add_boat(Boat('Deniz', 10.0, 'Ali', '1'))
        with self.assertRaises(ValueError):
            m.check_in('Deniz', 'A1', _d(1), _d(4))
        self.assertEqual(m.stays, [])

    def test_check_in_refuses_overlapping_stay(self):
        '''Aynı yerde 1-4 Haziran ve 3-6 Haziran konaklamaları çakıştığı için ikinci ValueError alır.'''
        m = _basic()
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        with self.assertRaises(ValueError):
            m.check_in('Ayla', 'A1', _d(3), _d(6))
        self.assertEqual(len(m.stays), 1)

    def test_check_in_refuses_stay_inside_other_stay(self):
        '''Aynı yerde 1-10 Haziran içindeki 3-4 Haziran konaklaması ValueError verir.'''
        m = _basic()
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(1), _d(10))
        with self.assertRaises(ValueError):
            m.check_in('Ayla', 'A1', _d(3), _d(4))

    def test_check_in_allows_departure_day_as_arrival(self):
        '''Çıkış günü olan 4 Haziranda aynı yere yeni tekne gelebilir; ValueError verilmez.'''
        m = _basic()
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.check_in('Ayla', 'A1', _d(4), _d(6))
        self.assertEqual(len(m.stays), 2)

    def test_check_in_allows_same_dates_on_other_berth(self):
        '''Aynı tarihler farklı bir yerde (B1) ValueError vermeden kabul edilir.'''
        m = _basic()
        m.add_berth(Berth('B1', 12.0))
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        s = m.check_in('Ayla', 'B1', _d(1), _d(4))
        self.assertEqual(s.berth_number, 'B1')

    def test_open_stay_blocks_later_dates(self):
        '''10 Haziranda çıkış tarihi boş girilen konaklama, sonraki 20-25 Haziran isteğini ValueError ile reddettirir.'''
        m = _basic()
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(10))
        with self.assertRaises(ValueError):
            m.check_in('Ayla', 'A1', _d(20), _d(25))

    def test_check_in_unknown_boat_or_berth_raises_keyerror(self):
        '''Bilinmeyen tekne adı veya yer numarası KeyError verir.'''
        m = _basic()
        with self.assertRaises(KeyError):
            m.check_in('Yok', 'A1', _d(1), _d(4))
        with self.assertRaises(KeyError):
            m.check_in('Deniz', 'Z9', _d(1), _d(4))

    def test_check_in_departure_before_arrival_refused(self):
        '''Çıkış tarihi giriş tarihinden önceyse ValueError verilir.'''
        m = _basic()
        with self.assertRaises(ValueError):
            m.check_in('Deniz', 'A1', _d(4), _d(1))


class SuggestTests(unittest.TestCase):
    def test_suggest_returns_berth_that_fits(self):
        '''10.0 m tekne için 8.0 m yer önerilmez, en fazla boyu 12.0 olan B1 önerilir.'''
        m = Marina()
        m.add_berth(Berth('A1', 8.0))
        m.add_berth(Berth('B1', 12.0))
        m.add_boat(Boat('Deniz', 10.0, 'Ali', '1'))
        self.assertEqual(m.suggest_berth('Deniz', _d(1), _d(4)).number, 'B1')

    def test_suggest_returns_none_when_no_berth_fits(self):
        '''Hiçbir boş yer tekne boyuna uymuyorsa suggest_berth None döndürür.'''
        m = Marina()
        m.add_berth(Berth('A1', 8.0))
        m.add_boat(Boat('Deniz', 10.0, 'Ali', '1'))
        self.assertIsNone(m.suggest_berth('Deniz', _d(1), _d(4)))

    def test_suggest_skips_occupied_berth(self):
        '''A1 2-3 Haziranda dolu olduğu için tekne 2-3 Haziranda B1 önerilir.'''
        m = _basic()
        m.add_berth(Berth('B1', 12.0))
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Ayla', 'A1', _d(1), _d(4))
        self.assertEqual(m.suggest_berth('Deniz', _d(2), _d(3)).number, 'B1')

    def test_suggest_treats_departure_day_as_free(self):
        '''A1 1-4 Haziranda dolu; 4-6 Haziran isteği için A1 hâlâ boş sayılır ve önerilir.'''
        m = _basic()
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Ayla', 'A1', _d(1), _d(4))
        self.assertEqual(m.suggest_berth('Deniz', _d(4), _d(6)).number, 'A1')

    def test_suggest_unknown_boat_raises_keyerror(self):
        '''Bilinmeyen tekne adı için suggest_berth KeyError verir.'''
        with self.assertRaises(KeyError):
            _basic().suggest_berth('Yok', _d(1), _d(4))


class UsageTests(unittest.TestCase):
    def test_record_usage_sets_values(self):
        '''record_usage(0, 100.0, 5.0) konaklamaya electricity_kwh 100.0 ve water_m3 5.0 yazar.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.record_usage(0, 100.0, 5.0)
        self.assertEqual(m.stays[0].electricity_kwh, 100.0)
        self.assertEqual(m.stays[0].water_m3, 5.0)

    def test_record_usage_accepts_zero(self):
        '''Elektrik ve su 0 olarak kaydedilebilir; ValueError verilmez.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.record_usage(0, 0, 0)
        self.assertEqual(m.stays[0].electricity_kwh, 0)
        self.assertEqual(m.stays[0].water_m3, 0)

    def test_record_usage_refuses_negative(self):
        '''Elektrik veya su negatifse ValueError verilir.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        with self.assertRaises(ValueError):
            m.record_usage(0, -1.0, 0.0)
        with self.assertRaises(ValueError):
            m.record_usage(0, 0.0, -1.0)

    def test_record_usage_unknown_stay_raises_keyerror(self):
        '''Olmayan konaklama numarası (index 5) için record_usage KeyError verir.'''
        m = _basic()
        with self.assertRaises(KeyError):
            m.record_usage(5, 1.0, 1.0)


class StayStateTests(unittest.TestCase):
    def test_checkout_sets_departure(self):
        '''checkout(0, 4 Haziran) açık konaklamanın departure alanını 4 Haziran yapar.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1))
        m.checkout(0, _d(4))
        self.assertEqual(m.stays[0].departure, _d(4))

    def test_checkout_before_arrival_refused(self):
        '''Çıkış tarihi giriş tarihinden önceyse checkout ValueError verir.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(4))
        with self.assertRaises(ValueError):
            m.checkout(0, _d(1))

    def test_mark_paid_sets_flag_only(self):
        '''mark_paid yalnızca paid bayrağını True yapar; elektrik ve çıkış tarihi değişmez.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.record_usage(0, 100.0, 5.0)
        m.mark_paid(0)
        self.assertTrue(m.stays[0].paid)
        self.assertEqual(m.stays[0].electricity_kwh, 100.0)
        self.assertEqual(m.stays[0].departure, _d(4))

    def test_unpaid_excludes_paid_stays(self):
        'unpaid() returns a list (sequence) of only the stays not flagged paid; after mark_paid(0) with two stays, it has length 1 and holds marina.stays[1].'
        m = _basic()
        m.add_berth(Berth('B1', 12.0))
        m.add_boat(Boat('Ayla', 8.0, 'Ayşe', '0555 111 11 11'))
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.check_in('Ayla', 'B1', _d(1), _d(4))
        m.mark_paid(0)
        unpaid = m.unpaid()
        self.assertEqual(len(unpaid), 1)
        self.assertIs(unpaid[0], m.stays[1])

    def test_mark_paid_unknown_stay_raises_keyerror(self):
        '''Olmayan konaklama numarası için mark_paid KeyError verir.'''
        with self.assertRaises(KeyError):
            _basic().mark_paid(3)


class SaveLoadTests(unittest.TestCase):
    def test_save_load_keeps_records(self):
        '''Kaydedilip yüklenen veride 'Deniz' teknesinin 'A1' yerindeki konaklaması; elektrik 100.0, çıkış 2026-06-04, ödendi bayrağı ve yer kaydı korunur.'''
        m = _basic()
        m.check_in('Deniz', 'A1', _d(1), _d(4))
        m.record_usage(0, 100.0, 5.0)
        m.mark_paid(0)
        p = _path()
        m.save(p)
        loaded = Marina.load(p)
        self.assertEqual(loaded.stays[0].boat_name, 'Deniz')
        self.assertEqual(loaded.stays[0].berth_number, 'A1')
        self.assertEqual(loaded.stays[0].departure, _d(4))
        self.assertEqual(loaded.stays[0].electricity_kwh, 100.0)
        self.assertEqual(loaded.unpaid(), [])
        self.assertEqual(loaded.suggest_berth('Deniz', _d(10), _d(12)).number, 'A1')

    def test_load_missing_file_gives_empty_marina(self):
        '''Dosya yoksa Marina.load boş bir Marina döndürür: konaklama yok, ödenmemiş yok.'''
        loaded = Marina.load(_path())
        self.assertEqual(loaded.stays, [])
        self.assertEqual(loaded.unpaid(), [])


class BillingTests(unittest.TestCase):
    def test_bill_charges_days_times_length_times_meter_fee(self):
        '''1-4 Haziran (3 gün), tekne 10.0 m, metre ücreti 40, kWh 3, m3 25, elektrik 100, su 5: days 3, per_meter 1200.0, electricity 300.0, water 125.0, total 1625.0.'''
        stay = Stay('Deniz', 'A1', _d(1), _d(4), 100.0, 5.0)
        boat = Boat('Deniz', 10.0, 'Ali', '1')
        r = bill(stay, boat, 40.0, 3.0, 25.0)
        self.assertEqual(r['days'], 3)
        self.assertAlmostEqual(r['per_meter'], 1200.0)
        self.assertAlmostEqual(r['electricity'], 300.0)
        self.assertAlmostEqual(r['water'], 125.0)
        self.assertAlmostEqual(r['total'], 1625.0)

    def test_bill_counts_at_least_one_day(self):
        '''Giriş ve çıkış aynı günse gün sayısı 1 olur: 9.5 m tekne, metre ücreti 2 ile per_meter 19.0.'''
        stay = Stay('Deniz', 'A1', _d(1), _d(1))
        boat = Boat('Deniz', 9.5, 'Ali', '1')
        r = bill(stay, boat, 2.0, 3.0, 25.0)
        self.assertEqual(r['days'], 1)
        self.assertAlmostEqual(r['per_meter'], 19.0)

    def test_bill_zero_rates_give_zero_total(self):
        "bill(stay, boat, price_per_metre_day, price_per_kwh, price_per_m3) with all prices 0.0 raises no ValueError and returns a dict with key 'total' equal to 0.0."
        stay = Stay('Deniz', 'A1', _d(1), _d(4), 100.0, 5.0)
        boat = Boat('Deniz', 10.0, 'Ali', '1')
        r = bill(stay, boat, 0.0, 0.0, 0.0)
        self.assertAlmostEqual(r['total'], 0.0)

    def test_bill_negative_fee_refused(self):
        '''Metre, kWh veya m3 ücreti negatifse bill ValueError verir.'''
        stay = Stay('Deniz', 'A1', _d(1), _d(4), 100.0, 5.0)
        boat = Boat('Deniz', 10.0, 'Ali', '1')
        with self.assertRaises(ValueError):
            bill(stay, boat, -1.0, 3.0, 25.0)
        with self.assertRaises(ValueError):
            bill(stay, boat, 40.0, -3.0, 25.0)
        with self.assertRaises(ValueError):
            bill(stay, boat, 40.0, 3.0, -25.0)


class MarinaProgramTests(unittest.TestCase):
    def test_berth_is_listed_after_adding(self):
        '''addberth A1 12 sonrası berths 'A1 en fazla 12.00 m' satırını gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['berths'], shows=['A1 en fazla 12.00 m'])

    def test_boat_and_owner_are_listed(self):
        '''addboat ile dört ayrı argüman 'Deniz Tekne', '9.5', 'Ali Yılmaz', '0555 000 00 00' verilir; boats 'Deniz Tekne', 'Ali Yılmaz' ve '0555 000 00 00' gösterir.'''
        run_program(self, 'marina.py', args=['addboat', 'Deniz Tekne', '9.5', 'Ali Yılmaz', '0555 000 00 00'])
        run_program(self, 'marina.py', args=['boats'], shows=['Deniz Tekne', 'Ali Yılmaz', '0555 000 00 00'])

    def test_typed_multi_word_names_are_taken_whole(self):
        '''Alanlar virgülle ayrılır ('addboat Deniz Tekne, 9.5, Ali Yılmaz, 0555 000 00 00'); boats listesi 'Deniz Tekne', 'Ali Yılmaz' ve '0555 000 00 00' gösterir.'''
        run_program(self, 'marina.py', stdin='addboat Deniz Tekne, 9.5, Ali Yılmaz, 0555 000 00 00\nboats\nquit\n', shows=['Deniz Tekne', 'Ali Yılmaz', '0555 000 00 00'])

    def test_suggests_berth_long_enough(self):
        '''10 m tekne için A1 (8 m) önerilmez; suggest 'Önerilen yer: B1' gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '8'])
        run_program(self, 'marina.py', args=['addberth', 'B1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz', '10', 'Ali', '0555'])
        run_program(self, 'marina.py', args=['suggest', 'Deniz', '2026-06-01', '2026-06-04'], shows=['Önerilen yer: B1'], hides=['Önerilen yer: A1'])

    def test_no_fitting_berth_says_so(self):
        '''Uygun boş yer yoksa suggest 'Uygun boş yer yok' gösterir ve stays listesinde konaklama oluşmaz.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '8'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz', '10', 'Ali', '0555'])
        run_program(self, 'marina.py', args=['suggest', 'Deniz', '2026-06-01', '2026-06-04'], shows=['Uygun boş yer yok'], hides=['Önerilen yer'])
        run_program(self, 'marina.py', args=['stays'], hides=['Deniz'])

    def test_overlapping_checkin_is_refused(self):
        '''Çakışan ikinci giriş 'Hata:' ile reddedilir; stays yalnız ilk konaklamayı '1 Deniz A1 2026-06-01 2026-06-04' olarak gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz', '10', 'Ali', '0555'])
        run_program(self, 'marina.py', args=['addboat', 'Ayla', '8', 'Ayşe', '0555 111'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz', 'A1', '2026-06-01', '2026-06-04'])
        run_program(self, 'marina.py', args=['checkin', 'Ayla', 'A1', '2026-06-03', '2026-06-05'], shows=['Hata:'])
        run_program(self, 'marina.py', args=['stays'], shows=['1 Deniz A1 2026-06-01 2026-06-04'], hides=['Ayla'])

    def test_checkin_on_departure_day_accepted(self):
        '''checkin 'Deniz' 'A1' 2026-06-01 2026-06-04, sonra 'Ayla' 'A1' 2026-06-04 2026-06-06 kabul edilir; stays '2 Ayla A1 2026-06-04 2026-06-06' satırını gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz', '10', 'Ali', '0555'])
        run_program(self, 'marina.py', args=['addboat', 'Ayla', '8', 'Ayşe', '0555 111'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz', 'A1', '2026-06-01', '2026-06-04'])
        run_program(self, 'marina.py', args=['checkin', 'Ayla', 'A1', '2026-06-04', '2026-06-06'], hides=['Hata:'])
        run_program(self, 'marina.py', args=['stays'], shows=['2 Ayla A1 2026-06-04 2026-06-06'])

    def test_boat_longer_than_berth_is_refused(self):
        '''10 m tekne 8 m yere giriş yapamaz: 'Hata:' gösterilir ve stays listesinde Deniz yoktur.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '8'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz', '10', 'Ali', '0555'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz', 'A1', '2026-06-01', '2026-06-04'], shows=['Hata:'])
        run_program(self, 'marina.py', args=['stays'], hides=['Deniz'])

    def test_usage_and_checkout_bill(self):
        '''rates 40 3 25 (metre, kWh, m3); checkin 3 argüman; usage 1 100 5; checkout 1 2026-06-04 'Gün: 3', 'Metre: 1200.00', 'Elektrik: 300.00', 'Su: 125.00', 'Toplam: 1625.00' gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz Tekne', '10.0', 'Ali Yılmaz', '0555 000 00 00'])
        run_program(self, 'marina.py', args=['rates', '40', '3', '25'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz Tekne', 'A1', '2026-06-01'])
        run_program(self, 'marina.py', args=['usage', '1', '100', '5'])
        run_program(self, 'marina.py', args=['checkout', '1', '2026-06-04'], shows=['Gün: 3', 'Metre: 1200.00', 'Elektrik: 300.00', 'Su: 125.00', 'Toplam: 1625.00'])

    def test_unpaid_lists_owner_and_amount(self):
        '''checkin 3 argüman, usage 1 100 5, checkout 1 2026-06-04 sonra unpaid 'Deniz Tekne', 'Ali Yılmaz' ve '1625.00' metinlerini gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz Tekne', '10.0', 'Ali Yılmaz', '0555 000 00 00'])
        run_program(self, 'marina.py', args=['rates', '40', '3', '25'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz Tekne', 'A1', '2026-06-01'])
        run_program(self, 'marina.py', args=['usage', '1', '100', '5'])
        run_program(self, 'marina.py', args=['checkout', '1', '2026-06-04'])
        run_program(self, 'marina.py', args=['unpaid'], shows=['Deniz Tekne', 'Ali Yılmaz', '1625.00'])

    def test_pay_marks_stay_paid(self):
        '''checkin 3 argüman, checkout 1 2026-06-04, pay 1; stays '1 Deniz Tekne A1 2026-06-01 2026-06-04 odendi' gösterir; unpaid 'Deniz Tekne' içermez.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz Tekne', '10.0', 'Ali Yılmaz', '0555 000 00 00'])
        run_program(self, 'marina.py', args=['rates', '40', '3', '25'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz Tekne', 'A1', '2026-06-01'])
        run_program(self, 'marina.py', args=['checkout', '1', '2026-06-04'])
        run_program(self, 'marina.py', args=['pay', '1'])
        run_program(self, 'marina.py', args=['stays'], shows=['1 Deniz Tekne A1 2026-06-01 2026-06-04 odendi'])
        run_program(self, 'marina.py', args=['unpaid'], hides=['Deniz Tekne'])

    def test_data_kept_after_restart(self):
        '''rates 40 3 25 (metre, kWh, m3); checkin 3 argüman; usage 1 100 5; checkout 1 2026-06-04 'Toplam: 1625.00' verir; sonraki stays '1 Deniz Tekne A1 2026-06-01 2026-06-04 odenmedi' gösterir.'''
        run_program(self, 'marina.py', args=['addberth', 'A1', '12'])
        run_program(self, 'marina.py', args=['addboat', 'Deniz Tekne', '10.0', 'Ali Yılmaz', '0555 000 00 00'])
        run_program(self, 'marina.py', args=['rates', '40', '3', '25'])
        run_program(self, 'marina.py', args=['checkin', 'Deniz Tekne', 'A1', '2026-06-01'])
        run_program(self, 'marina.py', args=['usage', '1', '100', '5'])
        run_program(self, 'marina.py', args=['checkout', '1', '2026-06-04'], shows=['Toplam: 1625.00'])
        run_program(self, 'marina.py', args=['stays'], shows=['1 Deniz Tekne A1 2026-06-01 2026-06-04 odenmedi'])

    def test_custom_file_path(self):
        '''--file mina.json verilirse kayıt bu dosyaya yazılır: mina.json içinde 'A1' bulunur.'''
        run_program(self, 'marina.py', args=['--file', 'mina.json', 'addberth', 'A1', '12'], creates={'mina.json': ['A1']})

    def test_default_file_is_marina_json(self):
        '''--file verilmezse kayıt marina.json dosyasına yazılır: içinde 'B2' bulunur.'''
        run_program(self, 'marina.py', args=['addberth', 'B2', '9'], creates={'marina.json': ['B2']})

    def test_invalid_input_keeps_going(self):
        '''Alanlar virgülle ayrılır; 'addberth A1, -5' 'Hata:' gösterir, sonraki 'addberth A1, 12' ile program devam eder ve berths 'A1 en fazla 12.00 m' gösterir; Traceback yoktur.'''
        run_program(self, 'marina.py', stdin='addberth A1, -5\naddberth A1, 12\nberths\nquit\n', shows=['Hata:', 'A1 en fazla 12.00 m'], hides=['Traceback'])

    def test_invalid_date_is_reported(self):
        '''Geçersiz tarih 2026-02-30 'Hata:' ile bildirilir ve Traceback gösterilmez.'''
        run_program(self, 'marina.py', stdin='suggest Deniz, 2026-02-30, 2026-03-01\nquit\n', shows=['Hata:'], hides=['Traceback'])

    def test_input_end_ends_program(self):
        '''Alanlar virgülle ayrılır ('addberth A1, 12'); girdi quit olmadan bittiğinde program normal biter ve 'A1 en fazla 12.00 m' satırını gösterir.'''
        run_program(self, 'marina.py', stdin='addberth A1, 12\nberths\n', shows=['A1 en fazla 12.00 m'])


if __name__ == '__main__':
    unittest.main()
