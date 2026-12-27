import unittest
from datetime import date

from hotel import Hotel


def make_hotel():
    return Hotel(
        room_types={"standard": (2, 100.0), "deluxe": (10, 1000.0)},
        seasons=[(date(2030, 1, 1), date(2030, 5, 31), 1.0),
         (date(2030, 6, 1), date(2030, 8, 31), 1.5),
         (date(2030, 9, 1), date(2030, 12, 31), 1.0)],
        occupancy_bands=[(90, 30), (80, 20), (50, 10)],
        penalty_bands=[(7, 0), (3, 30), (0, 60)],
    )


class BookingTests(unittest.TestCase):
    def test_book_returns_distinct_ids(self):
        """Iki ayri rezervasyon farkli rezervasyon id'leri doner."""
        h = make_hotel()
        a = h.book("deluxe", date(2030, 6, 10), date(2030, 6, 12))
        b = h.book("deluxe", date(2030, 6, 10), date(2030, 6, 12))
        self.assertNotEqual(a, b)

    def test_book_checkout_not_after_checkin_raises(self):
        """Cikis tarihi giris tarihinden sonra degilse ValueError firlatilir."""
        h = make_hotel()
        with self.assertRaises(ValueError):
            h.book("deluxe", date(2030, 6, 12), date(2030, 6, 12))
        with self.assertRaises(ValueError):
            h.book("deluxe", date(2030, 6, 12), date(2030, 6, 10))

    def test_book_unknown_type_raises(self):
        """Otelde olmayan oda tipi icin rezervasyon ValueError firlatir."""
        h = make_hotel()
        with self.assertRaises(ValueError):
            h.book("suite", date(2030, 6, 10), date(2030, 6, 11))


class AvailabilityTests(unittest.TestCase):
    def test_full_type_refuses_booking(self):
        """Standard (2 oda) tum odalari dolu bir gece icin yeni rezervasyon ValueError verir."""
        h = make_hotel()
        h.book("standard", date(2030, 6, 10), date(2030, 6, 12))
        h.book("standard", date(2030, 6, 10), date(2030, 6, 12))
        with self.assertRaises(ValueError):
            h.book("standard", date(2030, 6, 10), date(2030, 6, 11))

    def test_partial_overlap_refused(self):
        """Tarih araliginin tek bir gecesi dolu ise tum rezervasyon ValueError verir; reddedilen rezervasyon blok birakmaz."""
        h = make_hotel()
        h.book("standard", date(2030, 6, 11), date(2030, 6, 13))
        h.book("standard", date(2030, 6, 11), date(2030, 6, 13))
        with self.assertRaises(ValueError):
            h.book("standard", date(2030, 6, 10), date(2030, 6, 12))
        rid = h.book("standard", date(2030, 6, 10), date(2030, 6, 11))
        self.assertIsNotNone(rid)

    def test_checkout_day_is_free(self):
        """Bir rezervasyonun cikis gunu, bir sonraki misafirin giris gunune cakismaz."""
        h = make_hotel()
        h.book("standard", date(2030, 6, 10), date(2030, 6, 12))
        h.book("standard", date(2030, 6, 10), date(2030, 6, 12))
        rid = h.book("standard", date(2030, 6, 12), date(2030, 6, 14))
        self.assertIsNotNone(rid)

    def test_full_is_per_room_type(self):
        """Standard tipi dolu olsa da ayni gece deluxe tipi rezervasyona acik kalir."""
        h = make_hotel()
        h.book("standard", date(2030, 6, 10), date(2030, 6, 11))
        h.book("standard", date(2030, 6, 10), date(2030, 6, 11))
        rid = h.book("deluxe", date(2030, 6, 10), date(2030, 6, 11))
        self.assertIsNotNone(rid)


class RateTests(unittest.TestCase):
    def test_nightly_rate_season_edges(self):
        """Sezon sinirlarinda gecelik fiyat: 31 Mayis 100, 1 Haziran 150, 31 Agustos 150, 1 Eylul 100 (standard, bos otel)."""
        h = make_hotel()
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 5, 31)), 100.0)
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 6, 1)), 150.0)
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 8, 31)), 150.0)
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 9, 1)), 100.0)

    def test_occupancy_50_boundary(self):
        """Doluluk tam %50 iken (2 odadan 1'i dolu) band uygulanir: 150 -> 165."""
        h = make_hotel()
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 6, 15)), 150.0)
        h.book("standard", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 6, 15)), 165.0)

    def test_occupancy_below_50_no_rise(self):
        """Doluluk %40 iken (10 odadan 4'u dolu) fiyat artmaz: 1500; %50'de 1650."""
        h = make_hotel()
        for _ in range(4):
            h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1500.0)
        h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1650.0)

    def test_occupancy_80_and_90_bands(self):
        """Deluxe'de 7 dolu (%70) 1650, 8 dolu (%80) 1800, 9 dolu (%90) 1950 gecelik fiyat verir."""
        h = make_hotel()
        for _ in range(7):
            h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1650.0)
        h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1800.0)
        h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1950.0)

    def test_price_fixed_at_booking(self):
        """Rezervasyon anindaki fiyat sabit kalir: Misafir A 1800 ile rezerve eder; sonraki rezervasyon A'nin fiyatini degistirmez (iptal cezasi 1080 = %60 x 1800)."""
        h = make_hotel()
        for _ in range(8):
            h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1800.0)
        guest_a = h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        penalty = h.cancel(guest_a, date(2030, 6, 15))
        self.assertAlmostEqual(penalty, 1080.0)

    def test_rate_depends_on_own_type_occupancy(self):
        """Deluxe doluluku standard tipinin gecelik fiyatini degistirmez (standard 150 kalir)."""
        h = make_hotel()
        for _ in range(8):
            h.book("deluxe", date(2030, 6, 15), date(2030, 6, 16))
        self.assertAlmostEqual(h.nightly_rate("deluxe", date(2030, 6, 15)), 1800.0)
        self.assertAlmostEqual(h.nightly_rate("standard", date(2030, 6, 15)), 150.0)

    def test_nightly_rate_unknown_type_raises(self):
        """Otelde olmayan oda tipi icin gecelik fiyat ValueError firlatir."""
        h = make_hotel()
        with self.assertRaises(ValueError):
            h.nightly_rate("suite", date(2030, 6, 15))


class CancellationTests(unittest.TestCase):
    def test_penalty_bands_by_days(self):
        """Kalan gun 7 ise ceza %0, 3 ise %30, 2 ise %60 (150 TL'lik gecelik icin 0, 45, 90)."""
        h = make_hotel()
        a = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertAlmostEqual(h.cancel(a, date(2030, 6, 13)), 0.0)
        b = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertAlmostEqual(h.cancel(b, date(2030, 6, 17)), 45.0)
        c = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertAlmostEqual(h.cancel(c, date(2030, 6, 18)), 90.0)

    def test_cancel_on_checkin_day_and_after(self):
        """Giris gununde (0 gun) ve sonrasinda (-1 gun) iptal son bandin cezasini (%60) uygular ve rezervasyonu iptal eder."""
        h = make_hotel()
        a = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertAlmostEqual(h.cancel(a, date(2030, 6, 20)), 90.0)
        b = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertAlmostEqual(h.cancel(b, date(2030, 6, 21)), 90.0)

    def test_penalty_percent_of_total(self):
        """Ceza yuzdesi tum rezervasyon tutarinin yuzdesidir: 3 gece x 150 = 450, %30 = 135."""
        h = make_hotel()
        a = h.book("standard", date(2030, 6, 20), date(2030, 6, 23))
        self.assertAlmostEqual(h.cancel(a, date(2030, 6, 17)), 135.0)

    def test_cancel_releases_room(self):
        """Iptal edilen rezervasyonun odasi serbest kalir: dolu standard gecesinde bir iptalden sonra yeni rezervasyon kabul edilir."""
        h = make_hotel()
        a = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        with self.assertRaises(ValueError):
            h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        h.cancel(a, date(2030, 6, 15))
        rid = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        self.assertIsNotNone(rid)

    def test_cancel_unknown_id_raises(self):
        """Bilinmeyen rezervasyon id'si ile iptal KeyError firlatir."""
        h = make_hotel()
        with self.assertRaises(KeyError):
            h.cancel(999, date(2030, 6, 1))


class RevenueTests(unittest.TestCase):
    def test_monthly_revenue_nights_by_month(self):
        """Geceler kaldiklari ayda sayilir: 30 May (100), 31 May (100) mayisa; 1 Haziran (150) haziran'a yazilir."""
        h = make_hotel()
        h.book("standard", date(2030, 5, 30), date(2030, 6, 2))
        self.assertAlmostEqual(h.monthly_revenue(2030, 5), 200.0)
        self.assertAlmostEqual(h.monthly_revenue(2030, 6), 150.0)

    def test_monthly_revenue_penalty_in_cancel_month(self):
        """Iptal cezasi iptal ayinda gelir sayilir; iptal edilen geceler gelire girmez."""
        h = make_hotel()
        a = h.book("standard", date(2030, 6, 20), date(2030, 6, 21))
        h.cancel(a, date(2030, 6, 17))
        self.assertAlmostEqual(h.monthly_revenue(2030, 6), 45.0)
        b = h.book("standard", date(2030, 6, 30), date(2030, 7, 1))
        h.cancel(b, date(2030, 7, 1))
        self.assertAlmostEqual(h.monthly_revenue(2030, 6), 45.0)
        self.assertAlmostEqual(h.monthly_revenue(2030, 7), 90.0)

    def test_monthly_revenue_month_limits(self):
        """Ay 1 ve 12 kabul edilir (bos otelde 0.0); ay 0 ve 13 ValueError firlatir."""
        h = make_hotel()
        self.assertAlmostEqual(h.monthly_revenue(2030, 1), 0.0)
        self.assertAlmostEqual(h.monthly_revenue(2030, 12), 0.0)
        with self.assertRaises(ValueError):
            h.monthly_revenue(2030, 0)
        with self.assertRaises(ValueError):
            h.monthly_revenue(2030, 13)
