import unittest
from datetime import datetime, timedelta, timezone

from appointment_scheduler import Scheduler

UTC = timezone.utc
PLUS3 = timezone(timedelta(hours=3))


def at(day, hour, minute=0, tz=UTC):
    return datetime(2030, 1, day, hour, minute, tzinfo=tz)


class AvailabilityAndBookingTests(unittest.TestCase):
    def test_booking_inside_availability_is_recorded(self):
        "add_availability('alice',...) sonrası book('ann', False, start, end) boş olmayan, 'customer','employee','start','end' anahtarlı dict döndürmeli; değerler 'ann' ve 'alice' olmalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        rec = s.book('ann', False, at(1, 9), at(1, 10))
        self.assertIsNotNone(rec)
        self.assertEqual(rec['customer'], 'ann')
        self.assertEqual(rec['employee'], 'alice')
        self.assertEqual(rec['start'], at(1, 9))
        self.assertEqual(rec['end'], at(1, 10))

    def test_booking_exactly_equal_to_interval_accepted(self):
        """A booking whose span equals the free interval exactly is accepted."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        self.assertIsNotNone(s.book('ann', False, at(1, 9), at(1, 12)))

    def test_booking_before_interval_returns_none(self):
        """A booking starting before the free interval begins returns None."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        self.assertIsNone(s.book('ann', False, at(1, 8), at(1, 9)))

    def test_booking_extending_past_interval_end_returns_none(self):
        """A booking that ends after the free interval ends is not booked and returns None."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        self.assertIsNone(s.book('ann', False, at(1, 11), at(1, 13)))

    def test_add_availability_end_not_later_than_start_rejected(self):
        """add_availability raises ValueError when end is equal to or earlier than start."""
        s = Scheduler()
        with self.assertRaises(ValueError):
            s.add_availability('alice', at(1, 9), at(1, 9))
        with self.assertRaises(ValueError):
            s.add_availability('alice', at(1, 10), at(1, 9))

    def test_book_end_equal_to_start_rejected(self):
        """book raises ValueError when end is equal to start."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        with self.assertRaises(ValueError):
            s.book('ann', False, at(1, 9), at(1, 9))

    def test_book_end_before_start_rejected(self):
        """book raises ValueError when end is earlier than start."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        with self.assertRaises(ValueError):
            s.book('ann', False, at(1, 10), at(1, 9))

    def test_naive_datetime_rejected_in_book(self):
        """book raises ValueError when start or end is a naive datetime without time zone."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        naive_start = datetime(2030, 1, 1, 9)
        with self.assertRaises(ValueError):
            s.book('ann', False, naive_start, at(1, 10))

    def test_naive_datetime_rejected_in_add_availability(self):
        """add_availability raises ValueError when a bound is a naive datetime."""
        s = Scheduler()
        with self.assertRaises(ValueError):
            s.add_availability('alice', datetime(2030, 1, 1, 9), at(1, 12))

    def test_no_free_employee_returns_none(self):
        """book returns None, not an exception, when no employee has the span free."""
        s = Scheduler()
        self.assertIsNone(s.book('ann', False, at(1, 9), at(1, 10)))

    def test_employees_list_restricts_candidates(self):
        "book(..., employees=['bob']) yalnız listedeki çalışanları dikkate almalı ve 'employee' 'bob' olmalı; employees=['carol'] gibi uygun çalışan yoksa None dönmeli."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.add_availability('bob', at(1, 9), at(1, 12))
        rec = s.book('ann', False, at(1, 9), at(1, 10), employees=['bob'])
        self.assertEqual(rec['employee'], 'bob')
        self.assertIsNone(s.book('cem', False, at(1, 9), at(1, 10), employees=['carol']))

    def test_omitted_employees_considers_all(self):
        "Scheduler.book with employees omitted considers all added employees; returns a dict whose 'employee' is the name string of the only employee free for the span (e.g. 'bob')."
        s = Scheduler()
        s.add_availability('bob', at(1, 9), at(1, 12))
        rec = s.book('ann', False, at(1, 9), at(1, 10))
        self.assertEqual(rec['employee'], 'bob')

    def test_record_employee_is_single_name(self):
        """A booked appointment records exactly one employee name as a string."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.add_availability('bob', at(1, 9), at(1, 12))
        rec = s.book('ann', False, at(1, 9), at(1, 10))
        self.assertIsInstance(rec['employee'], str)
        self.assertIn(rec['employee'], ('alice', 'bob'))

    def test_record_times_are_utc_instants(self):
        """Record start and end are the same instants expressed in UTC, whatever zone was given."""
        s = Scheduler()
        s.add_availability('alice', at(1, 6, tz=UTC), at(1, 12, tz=UTC))
        rec = s.book('ann', False, at(1, 9, tz=PLUS3), at(1, 10, tz=PLUS3))
        self.assertEqual(rec['start'], at(1, 6))
        self.assertEqual(rec['end'], at(1, 7))
        self.assertEqual(rec['start'].utcoffset(), timedelta(0))


class OverlapTests(unittest.TestCase):
    def test_overlapping_booking_same_employee_refused(self):
        """A booking overlapping an existing booking of the same employee returns None."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        self.assertIsNotNone(s.book('ann', False, at(1, 9), at(1, 10), employees=['alice']))
        self.assertIsNone(s.book('bob', False, at(1, 9, 30), at(1, 10, 30), employees=['alice']))

    def test_touching_bookings_both_accepted(self):
        """Two bookings for one employee where one ends exactly when the other starts are both accepted."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        self.assertIsNotNone(s.book('ann', False, at(1, 9), at(1, 10), employees=['alice']))
        self.assertIsNotNone(s.book('bob', False, at(1, 10), at(1, 11), employees=['alice']))

    def test_conflict_moves_to_other_employee(self):
        "When the first free employee (e.g. 'alice') is busy, Scheduler.book without employees books the same span with another free employee; the returned dict's 'employee' is that name string (e.g. 'bob')."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.add_availability('bob', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        rec = s.book('bob', False, at(1, 9), at(1, 10))
        self.assertIsNotNone(rec)
        self.assertEqual(rec['employee'], 'bob')

    def test_same_instant_in_different_zones_overlaps(self):
        """Bookings given in different zones are compared as instants: the same instant conflicts."""
        s = Scheduler()
        s.add_availability('alice', at(1, 6, tz=UTC), at(1, 12, tz=UTC))
        self.assertIsNotNone(s.book('ann', False, at(1, 9, tz=PLUS3), at(1, 10, tz=PLUS3), employees=['alice']))
        self.assertIsNone(s.book('bob', False, at(1, 6, 30, tz=UTC), at(1, 7, 30, tz=UTC), employees=['alice']))

    def test_different_zone_non_overlapping_accepted(self):
        """A booking in another zone that starts exactly when the other ends is accepted."""
        s = Scheduler()
        s.add_availability('alice', at(1, 6, tz=UTC), at(1, 12, tz=UTC))
        s.book('ann', False, at(1, 9, tz=PLUS3), at(1, 10, tz=PLUS3), employees=['alice'])
        self.assertIsNotNone(s.book('bob', False, at(1, 7, tz=UTC), at(1, 8, tz=UTC), employees=['alice']))

    def test_interval_crossing_midnight_booked_inside(self):
        """An availability interval crossing midnight accepts a booking that also crosses midnight."""
        s = Scheduler()
        s.add_availability('alice', at(1, 22), at(2, 2))
        rec = s.book('ann', False, at(1, 23), at(2, 1))
        self.assertIsNotNone(rec)
        self.assertEqual(rec['end'], at(2, 1))

    def test_midnight_crossing_booking_conflicts_on_next_day(self):
        """A booking crossing midnight is checked on its full span, so a next-day overlap is refused."""
        s = Scheduler()
        s.add_availability('alice', at(1, 22), at(2, 6))
        self.assertIsNotNone(s.book('ann', False, at(1, 23), at(2, 1), employees=['alice']))
        self.assertIsNone(s.book('bob', False, at(2, 0, 30), at(2, 0, 45), employees=['alice']))

    def test_booking_before_midnight_start_outside_interval(self):
        """A booking starting before the crossing-midnight interval begins is not booked."""
        s = Scheduler()
        s.add_availability('alice', at(1, 22), at(2, 6))
        self.assertIsNone(s.book('ann', False, at(1, 21, 30), at(1, 22, 30), employees=['alice']))


class BookManyTests(unittest.TestCase):
    def test_results_in_input_order_with_none_for_unfree(self):
        "book_many, istek sırasıyla aynı uzunlukta bir liste döndürmeli; her kayıt 'customer' anahtarlı dict veya yerleştirilemeyen istek için None olmalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 10))
        res = s.book_many([('a', False, at(1, 9), at(1, 10)), ('b', False, at(1, 9), at(1, 10))])
        self.assertEqual(len(res), 2)
        self.assertIsNotNone(res[0])
        self.assertEqual(res[0]['customer'], 'a')
        self.assertIsNone(res[1])

    def test_priority_served_before_regular_in_same_call(self):
        "book_many((müşteri, öncelik_bayrağı, start, end) demetleri) çağrısında ('vip', True) isteği, önce gelen ('regular', False) isteğini geçmeli; sonuç 'customer' 'vip' olmalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 10))
        res = s.book_many([('regular', False, at(1, 9), at(1, 10)), ('vip', True, at(1, 9), at(1, 10))])
        self.assertIsNone(res[0])
        self.assertIsNotNone(res[1])
        self.assertEqual(res[1]['customer'], 'vip')

    def test_priority_and_non_conflicting_both_booked(self):
        """Non-conflicting requests in one call are all booked, with priority applied only where they compete."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 11))
        res = s.book_many([('regular', False, at(1, 10), at(1, 11)), ('vip', True, at(1, 9), at(1, 10))])
        self.assertIsNotNone(res[0])
        self.assertIsNotNone(res[1])

    def test_existing_booking_never_removed(self):
        """A priority request does not take away an existing booking; it gets None."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 10))
        self.assertIsNotNone(s.book('regular', False, at(1, 9), at(1, 10)))
        res = s.book_many([('vip', True, at(1, 9), at(1, 10))])
        self.assertEqual(res, [None])

    def test_book_many_end_not_later_rejected(self):
        """book_many raises ValueError when a request has end not later than start."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        with self.assertRaises(ValueError):
            s.book_many([('a', False, at(1, 10), at(1, 9))])
        with self.assertRaises(ValueError):
            s.book_many([('a', True, at(1, 10), at(1, 10))])

    def test_book_many_naive_datetime_rejected(self):
        """book_many raises ValueError when a request uses a naive datetime."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        with self.assertRaises(ValueError):
            s.book_many([('a', False, datetime(2030, 1, 1, 9), at(1, 10))])


class CancelTests(unittest.TestCase):
    def test_cancel_returns_none(self):
        """cancel(employee, start, end) returns None after removing the booking."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10))
        self.assertIsNone(s.cancel('alice', at(1, 9), at(1, 10)))

    def test_cancel_frees_span_for_book(self):
        "cancel('alice', start, end) sonrası book('bob', False, start, end, employees=['alice']) kayıt dönmeli; 'customer' 'bob', 'employee' 'alice' olmalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.cancel('alice', at(1, 9), at(1, 10))
        rec = s.book('bob', False, at(1, 9), at(1, 10), employees=['alice'])
        self.assertIsNotNone(rec)
        self.assertEqual(rec['customer'], 'bob')
        self.assertEqual(rec['employee'], 'alice')

    def test_cancel_frees_span_for_book_many(self):
        "cancel('alice', start, end) sonrası book_many([('bob', False, start, end, ['alice'])]) sonucunda 'customer' anahtarlı dolu kayıt dönmeli ve 'customer' 'bob' olmalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.cancel('alice', at(1, 9), at(1, 10))
        res = s.book_many([('bob', False, at(1, 9), at(1, 10), ['alice'])])
        self.assertIsNotNone(res[0])
        self.assertEqual(res[0]['customer'], 'bob')

    def test_cancel_then_book_gives_new_customer_record(self):
        "cancel('alice', start, end) sonrası book('cem', True, start, end) döndürdüğü kayıt 'customer' 'cem', 'start' ve 'end' değerlerini aynı UTC anlarıyla içermeli; iptal edilen 'ann' olmamalı."
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10))
        s.cancel('alice', at(1, 9), at(1, 10))
        rec = s.book('cem', True, at(1, 9), at(1, 10))
        self.assertEqual(rec['customer'], 'cem')
        self.assertEqual(rec['start'], at(1, 9))
        self.assertEqual(rec['end'], at(1, 10))

    def test_cancel_identifies_booking_by_utc_instant(self):
        """cancel matches the booking by UTC instants, so the same span given in another zone cancels it."""
        s = Scheduler()
        s.add_availability('alice', at(1, 6, tz=UTC), at(1, 12, tz=UTC))
        s.book('ann', False, at(1, 6, tz=UTC), at(1, 7, tz=UTC), employees=['alice'])
        s.cancel('alice', at(1, 9, tz=PLUS3), at(1, 10, tz=PLUS3))
        self.assertIsNotNone(s.book('bob', False, at(1, 6, tz=UTC), at(1, 7, tz=UTC), employees=['alice']))

    def test_cancel_does_not_change_other_bookings(self):
        """Cancelling one booking leaves the other bookings of that employee in place, still blocking overlaps."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.book('bob', False, at(1, 10), at(1, 11), employees=['alice'])
        s.cancel('alice', at(1, 9), at(1, 10))
        self.assertIsNone(s.book('cem', False, at(1, 10, 30), at(1, 10, 45), employees=['alice']))
        self.assertIsNone(s.book('cem', False, at(1, 10), at(1, 11), employees=['alice']))

    def test_cancel_affects_only_named_employee(self):
        """Cancel frees the span only for the named employee; another employee's booking in that span still blocks."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.add_availability('bob', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.book('ann', False, at(1, 9), at(1, 10), employees=['bob'])
        s.cancel('alice', at(1, 9), at(1, 10))
        self.assertIsNone(s.book('cem', False, at(1, 9), at(1, 10), employees=['bob']))
        self.assertIsNotNone(s.book('cem', False, at(1, 9), at(1, 10), employees=['alice']))

    def test_cancelled_span_no_longer_blocks_overlap(self):
        """A cancelled booking no longer blocks an overlapping booking for the same employee."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.cancel('alice', at(1, 9), at(1, 10))
        self.assertIsNotNone(s.book('bob', False, at(1, 9, 30), at(1, 10, 30), employees=['alice']))

    def test_cancel_keeps_availability(self):
        """Cancel does not change availability: a span outside the free interval is still refused after cancel."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 12))
        s.book('ann', False, at(1, 9), at(1, 10), employees=['alice'])
        s.cancel('alice', at(1, 9), at(1, 10))
        self.assertIsNone(s.book('bob', False, at(1, 8), at(1, 9), employees=['alice']))
