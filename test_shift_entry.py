import unittest
from shift_entry import Shift
from overtime_rules import split_week, week_of
from payroll import Payroll


class ShiftTests(unittest.TestCase):
    def test_example_minutes_and_night(self):
        '''Shift('ali',0,'21:00','07:00') has minutes() 600 and night_minutes() 480.'''
        s = Shift('ali', 0, '21:00', '07:00')
        self.assertEqual(s.minutes(), 600)
        self.assertEqual(s.night_minutes(), 480)

    def test_example_span(self):
        '''Shift('ali',0,'21:00','07:00') has span (1260, 1860): absolute start 21:00 of day 0 and end start+minutes.'''
        self.assertEqual(Shift('ali', 0, '21:00', '07:00').span(), (1260, 1860))

    def test_day_shift_minutes_no_night(self):
        '''Shift 09:00-17:00 has minutes() 480 and night_minutes() 0.'''
        s = Shift('ali', 0, '09:00', '17:00')
        self.assertEqual(s.minutes(), 480)
        self.assertEqual(s.night_minutes(), 0)

    def test_overnight_minutes_plain(self):
        '''Shift 22:00-06:00 (end before start) has minutes() 480 and night_minutes() 480.'''
        s = Shift('ali', 0, '22:00', '06:00')
        self.assertEqual(s.minutes(), 480)
        self.assertEqual(s.night_minutes(), 480)

    def test_end_at_midnight_is_next_day(self):
        '''Shift 23:00-00:00 (end equal to 00:00 is before start) has minutes() 60.'''
        self.assertEqual(Shift('ali', 0, '23:00', '00:00').minutes(), 60)

    def test_night_window_partial(self):
        '''Shift 18:00-23:00 has night_minutes() 60 (only 22:00-23:00 is night).'''
        self.assertEqual(Shift('ali', 0, '18:00', '23:00').night_minutes(), 60)

    def test_night_window_edges(self):
        '''Night window is 22:00-06:00: 05:00-06:00 gives 60, 06:00-22:00 gives 0, 21:00-22:00 gives 0, 22:00-23:00 gives 60.'''
        self.assertEqual(Shift('a', 0, '05:00', '06:00').night_minutes(), 60)
        self.assertEqual(Shift('a', 0, '06:00', '22:00').night_minutes(), 0)
        self.assertEqual(Shift('a', 0, '21:00', '22:00').night_minutes(), 0)
        self.assertEqual(Shift('a', 0, '22:00', '23:00').night_minutes(), 60)

    def test_span_day_shift(self):
        '''Shift('a',2,'09:00','10:00') has span (3420, 3480) = (2*1440+540, 2*1440+600).'''
        self.assertEqual(Shift('a', 2, '09:00', '10:00').span(), (3420, 3480))

    def test_span_overnight_ends_next_day(self):
        '''Shift('a',3,'22:00','06:00') has span (5640, 6120): the absolute end lies 480 minutes after the start.'''
        self.assertEqual(Shift('a', 3, '22:00', '06:00').span(), (5640, 6120))

    def test_start_equal_end_rejected(self):
        '''Shift with start equal to end raises ValueError.'''
        with self.assertRaises(ValueError):
            Shift('a', 0, '09:00', '09:00')

    def test_empty_worker_rejected(self):
        '''Shift with an empty worker name raises ValueError.'''
        with self.assertRaises(ValueError):
            Shift('', 0, '09:00', '10:00')

    def test_negative_day_rejected_zero_accepted(self):
        '''Shift with day -1 raises ValueError; day 0 is accepted.'''
        with self.assertRaises(ValueError):
            Shift('a', -1, '09:00', '10:00')
        self.assertEqual(Shift('a', 0, '09:00', '10:00').minutes(), 60)

    def test_malformed_times_rejected(self):
        '''Times not in strict HH:MM form (e.g. 9:00, 24:00, 12:60, 1200, 12:5a) raise ValueError.'''
        bad = ['9:00', '24:00', '12:60', '1200', '12:5a', 'ab:cd', '12:00:00', '']
        for t in bad:
            with self.subTest(t=t):
                with self.assertRaises(ValueError):
                    Shift('a', 0, t, '23:59')
                with self.assertRaises(ValueError):
                    Shift('a', 0, '00:00', t)

    def test_boundary_times_accepted(self):
        '''Times 00:00 and 23:59 are valid; 00:00-00:01 has minutes() 1 and 23:58-23:59 has minutes() 1.'''
        self.assertEqual(Shift('a', 0, '00:00', '00:01').minutes(), 1)
        self.assertEqual(Shift('a', 0, '23:58', '23:59').minutes(), 1)


class OvertimeRulesTests(unittest.TestCase):
    def test_under_daily_limit(self):
        '''split_week({0: 479}) is (479, 0) and split_week({0: 480}) is (480, 0).'''
        self.assertEqual(split_week({0: 479}), (479, 0))
        self.assertEqual(split_week({0: 480}), (480, 0))

    def test_daily_excess_is_overtime(self):
        '''split_week({0: 481}) is (480, 1); split_week({0: 600, 1: 300}) is (780, 120).'''
        self.assertEqual(split_week({0: 481}), (480, 1))
        self.assertEqual(split_week({0: 600, 1: 300}), (780, 120))

    def test_weekly_normal_exactly_2400_no_overtime(self):
        '''Five days of 480 minutes give (2400, 0): a normal total of exactly 2400 is not moved.'''
        self.assertEqual(split_week({d: 480 for d in range(5)}), (2400, 0))

    def test_weekly_excess_moved_to_overtime(self):
        '''Six days of 480 minutes give (2400, 480): normal above 2400 moves to overtime.'''
        self.assertEqual(split_week({d: 480 for d in range(6)}), (2400, 480))

    def test_weekly_2401_moves_one_minute(self):
        '''Five days of 480 plus day 5 with 1 minute give (2400, 1).'''
        dm = {d: 480 for d in range(5)}
        dm[5] = 1
        self.assertEqual(split_week(dm), (2400, 1))

    def test_empty_week(self):
        '''split_week({}) returns (0, 0).'''
        self.assertEqual(split_week({}), (0, 0))

    def test_week_of_floor_by_seven(self):
        '''week_of gives day // 7: week_of(0)=0, week_of(6)=0, week_of(7)=1, week_of(13)=1, week_of(14)=2.'''
        self.assertEqual(week_of(0), 0)
        self.assertEqual(week_of(6), 0)
        self.assertEqual(week_of(7), 1)
        self.assertEqual(week_of(13), 1)
        self.assertEqual(week_of(14), 2)


class PayrollAddTests(unittest.TestCase):
    def test_unknown_worker_add_keyerror(self):
        '''Payroll.add raises KeyError when the shift's worker is not in rates.'''
        p = Payroll({'ali': 1000})
        with self.assertRaises(KeyError):
            p.add(Shift('bo', 0, '09:00', '10:00'))

    def test_overlap_rejected(self):
        '''Adding 11:00-13:00 after 09:00-12:00 on the same day for the same worker raises ValueError.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '12:00'))
        with self.assertRaises(ValueError):
            p.add(Shift('ali', 0, '11:00', '13:00'))

    def test_containment_rejected_in_either_order(self):
        '''A shift 10:00-11:00 inside 09:00-17:00 raises ValueError in both add orders.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '17:00'))
        with self.assertRaises(ValueError):
            p.add(Shift('ali', 0, '10:00', '11:00'))
        q = Payroll({'ali': 1000})
        q.add(Shift('ali', 0, '10:00', '11:00'))
        with self.assertRaises(ValueError):
            q.add(Shift('ali', 0, '09:00', '17:00'))

    def test_touching_endpoints_allowed(self):
        '''Shifts 09:00-12:00 and 12:00-14:00 of the same worker can both be added, in either order.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '12:00'))
        p.add(Shift('ali', 0, '12:00', '14:00'))
        q = Payroll({'ali': 1000})
        q.add(Shift('ali', 0, '12:00', '14:00'))
        q.add(Shift('ali', 0, '09:00', '12:00'))
        self.assertEqual(p.summary('ali')['regular'], 300)
        self.assertEqual(q.summary('ali')['regular'], 300)

    def test_overnight_overlap_rejected(self):
        '''Overnight 22:00-06:00 on day 0 overlaps 05:00-07:00 on day 1 and raises ValueError.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '22:00', '06:00'))
        with self.assertRaises(ValueError):
            p.add(Shift('ali', 1, '05:00', '07:00'))

    def test_touching_across_midnight_allowed(self):
        '''Overnight 22:00-06:00 on day 0 and 06:00-08:00 on day 1 touch at one endpoint and are both accepted.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '22:00', '06:00'))
        p.add(Shift('ali', 1, '06:00', '08:00'))
        self.assertEqual(p.summary('ali')['regular'], 600)

    def test_other_worker_no_conflict(self):
        '''Two different workers may have shifts at the same time without ValueError.'''
        p = Payroll({'ali': 1000, 'bo': 1000})
        p.add(Shift('ali', 0, '09:00', '12:00'))
        p.add(Shift('bo', 0, '10:00', '11:00'))
        self.assertEqual(p.summary('bo')['regular'], 60)

    def test_other_day_no_conflict(self):
        '''The same clock times on day 0 and day 1 do not overlap and are both accepted.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '17:00'))
        p.add(Shift('ali', 1, '09:00', '17:00'))
        self.assertEqual(p.summary('ali')['regular'], 960)


class PayrollSummaryTests(unittest.TestCase):
    def test_summary_unknown_worker_keyerror(self):
        '''Payroll.summary raises KeyError for a worker not in rates.'''
        with self.assertRaises(KeyError):
            Payroll({'ali': 1000}).summary('bo')

    def test_summary_no_shifts_zeros(self):
        '''A worker with rates but no shifts has summary regular 0, overtime 0, night 0, pay 0.'''
        self.assertEqual(Payroll({'ali': 1000}).summary('ali'),
                         {'regular': 0, 'overtime': 0, 'night': 0, 'pay': 0})

    def test_summary_keys(self):
        '''summary returns a dict whose keys are exactly regular, overtime, night and pay.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '10:00'))
        self.assertEqual(set(p.summary('ali').keys()), {'regular', 'overtime', 'night', 'pay'})

    def test_regular_day_pay(self):
        '''One 09:00-17:00 shift at rate 1000 gives regular 480, overtime 0, night 0, pay 8000.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '17:00'))
        self.assertEqual(p.summary('ali'), {'regular': 480, 'overtime': 0, 'night': 0, 'pay': 8000})

    def test_overtime_day_pay(self):
        '''One 09:00-19:00 shift at rate 1000 gives regular 480, overtime 120, pay 11000.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '19:00'))
        s = p.summary('ali')
        self.assertEqual(s['regular'], 480)
        self.assertEqual(s['overtime'], 120)
        self.assertEqual(s['pay'], 11000)

    def test_example_summary(self):
        '''Shift('ali',0,'21:00','07:00') at rate 1000 gives regular 480, overtime 120, night 480, pay 13000.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '21:00', '07:00'))
        self.assertEqual(p.summary('ali'), {'regular': 480, 'overtime': 120, 'night': 480, 'pay': 13000})

    def test_overnight_belongs_to_its_day(self):
        '''Overnight 22:00-06:00 on day 0 at rate 1000 gives regular 480, overtime 0, night 480, pay 10000.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '22:00', '06:00'))
        self.assertEqual(p.summary('ali'), {'regular': 480, 'overtime': 0, 'night': 480, 'pay': 10000})

    def test_same_day_shifts_summed(self):
        '''Shifts 09:00-12:00 and 13:00-17:00 on day 0 add up to regular 420 and pay 7000 at rate 1000.'''
        p = Payroll({'ali': 1000})
        p.add(Shift('ali', 0, '09:00', '12:00'))
        p.add(Shift('ali', 0, '13:00', '17:00'))
        self.assertEqual(p.summary('ali')['regular'], 420)
        self.assertEqual(p.summary('ali')['pay'], 7000)

    def test_weekly_cap_in_summary(self):
        '''Six 09:00-17:00 shifts on days 0-5 at rate 1000 give regular 2400, overtime 480, pay 52000.'''
        p = Payroll({'ali': 1000})
        for d in range(6):
            p.add(Shift('ali', d, '09:00', '17:00'))
        self.assertEqual(p.summary('ali'), {'regular': 2400, 'overtime': 480, 'night': 0, 'pay': 52000})

    def test_weeks_split_separately(self):
        '''Five 480-minute days in week 0 (days 0-4) and five in week 1 (days 7-11) give regular 4800, overtime 0, pay 80000.'''
        p = Payroll({'ali': 1000})
        for d in list(range(5)) + list(range(7, 12)):
            p.add(Shift('ali', d, '09:00', '17:00'))
        self.assertEqual(p.summary('ali'), {'regular': 4800, 'overtime': 0, 'night': 0, 'pay': 80000})

    def test_pay_rounds_half_up(self):
        '''At rate 1, 30 minutes gives pay 1 (0.5 rounds up) and 90 minutes gives pay 2 (1.5 rounds up).'''
        p = Payroll({'ali': 1})
        p.add(Shift('ali', 0, '09:00', '09:30'))
        self.assertEqual(p.summary('ali')['pay'], 1)
        q = Payroll({'ali': 1})
        q.add(Shift('ali', 0, '09:00', '10:30'))
        self.assertEqual(q.summary('ali')['pay'], 2)

    def test_pay_rounds_down_below_half(self):
        '''At rate 1, 29 minutes gives pay 0 (0.48 rounds down).'''
        p = Payroll({'ali': 1})
        p.add(Shift('ali', 0, '09:00', '09:29'))
        self.assertEqual(p.summary('ali')['pay'], 0)

    def test_pay_uses_worker_rate(self):
        '''Worker bo with rate 2000 and one 09:00-17:00 shift gets pay 16000 while ali at rate 1000 is unaffected.'''
        p = Payroll({'ali': 1000, 'bo': 2000})
        p.add(Shift('bo', 0, '09:00', '17:00'))
        p.add(Shift('ali', 0, '09:00', '10:00'))
        self.assertEqual(p.summary('bo')['pay'], 16000)
        self.assertEqual(p.summary('ali')['pay'], 1000)


if __name__ == '__main__':
    unittest.main()
