import unittest
from datetime import datetime, timedelta, timezone

from appointment_scheduler import Scheduler

UTC = timezone.utc
PLUS3 = timezone(timedelta(hours=3))


def at(day, hour, minute=0, tz=UTC):
    return datetime(2030, 1, day, hour, minute, tzinfo=tz)


class AvailabilityAndBookingTests(unittest.TestCase):
    def test_booking_inside_availability_is_recorded(self):
        """A booking inside a free interval returns a record with customer, employee, start and end."""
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
        """With employees given, only the listed employees are considered; none free gives None."""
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
        """book_many returns one result per request in input order; a request that cannot be booked gives None."""
        s = Scheduler()
        s.add_availability('alice', at(1, 9), at(1, 10))
        res = s.book_many([('a', False, at(1, 9), at(1, 10)), ('b', False, at(1, 9), at(1, 10))])
        self.assertEqual(len(res), 2)
        self.assertIsNotNone(res[0])
        self.assertEqual(res[0]['customer'], 'a')
        self.assertIsNone(res[1])

    def test_priority_served_before_regular_in_same_call(self):
        """In one book_many call a priority request wins over an earlier regular request for the same time."""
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

