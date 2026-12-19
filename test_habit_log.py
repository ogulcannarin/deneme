import unittest
import uuid
from habit_log import HabitLog


def _path():
    return '/tmp/habit_' + uuid.uuid4().hex + '.db'


def _log():
    return HabitLog(_path())


def _run_log():
    log = _log()
    log.add('run', [0, 2, 4])
    for d in ['2026-03-02', '2026-03-04', '2026-03-06', '2026-03-09']:
        log.check('run', d)
    return log


class StorageTests(unittest.TestCase):
    def test_open_creates_empty_log(self):
        '''Opening a new database path gives a log with no habits.'''
        log = _log()
        self.assertEqual(log.habits(), [])
        log.close()

    def test_reopen_sees_habits_and_marks(self):
        '''A new HabitLog on the same file sees earlier habits and marks, so check on a marked day returns False.'''
        p = _path()
        log = HabitLog(p)
        log.add('run', [0])
        self.assertTrue(log.check('run', '2026-03-02'))
        log.close()
        log2 = HabitLog(p)
        self.assertEqual(log2.habits(), ['run'])
        self.assertFalse(log2.check('run', '2026-03-02'))
        log2.close()

    def test_close_returns_none(self):
        '''close() returns None.'''
        log = _log()
        self.assertIsNone(log.close())


class AddTests(unittest.TestCase):
    def test_add_returns_none(self):
        '''add returns None.'''
        log = _log()
        self.assertIsNone(log.add('run', [0]))
        log.close()

    def test_added_habit_listed(self):
        '''After add, habits() lists the new name.'''
        log = _log()
        log.add('run', [0, 2, 4])
        self.assertEqual(log.habits(), ['run'])
        log.close()

    def test_add_rejects_empty_weekdays(self):
        '''add with an empty weekday list raises ValueError.'''
        log = _log()
        with self.assertRaises(ValueError):
            log.add('run', [])
        log.close()

    def test_add_rejects_weekday_out_of_range(self):
        '''add with a weekday of 7, -1 or 9 inside the list raises ValueError.'''
        log = _log()
        for bad in [[7], [-1], [0, 9]]:
            with self.assertRaises(ValueError):
                log.add('run', bad)
        log.close()

    def test_add_accepts_weekday_bounds(self):
        '''Weekdays 0 and 6 are both accepted by add.'''
        log = _log()
        log.add('a', [0])
        log.add('b', [6])
        self.assertEqual(log.habits(), ['a', 'b'])
        log.close()

    def test_add_rejects_repeated_weekday(self):
        '''add with a repeated weekday raises ValueError.'''
        log = _log()
        with self.assertRaises(ValueError):
            log.add('run', [2, 2])
        log.close()

    def test_add_rejects_existing_name(self):
        '''add with a name that already exists raises ValueError.'''
        log = _log()
        log.add('run', [0])
        with self.assertRaises(ValueError):
            log.add('run', [1])
        log.close()

    def test_habits_sorted(self):
        '''habits() returns names in ascending sorted order.'''
        log = _log()
        log.add('b', [0])
        log.add('a', [1])
        log.add('c', [2])
        self.assertEqual(log.habits(), ['a', 'b', 'c'])
        log.close()


class CheckTests(unittest.TestCase):
    def test_check_true_then_false(self):
        '''check returns True when the day is newly marked and False when it was already marked.'''
        log = _run_log()
        self.assertTrue(log.check('run', '2026-03-11'))
        self.assertFalse(log.check('run', '2026-03-11'))
        log.close()

    def test_check_unplanned_day_raises_value_error(self):
        "For habit 'run' planned on [0, 2, 4], check('run', '2026-03-03') (a Tuesday, not planned) raises ValueError."
        log = _run_log()
        with self.assertRaises(ValueError):
            log.check('run', '2026-03-03')
        log.close()

    def test_weekday_bounds_monday_and_sunday(self):
        '''A habit planned on 0 can be checked on Monday and one planned on 6 on Sunday 2026-03-08.'''
        log = _log()
        log.add('a', [0])
        log.add('b', [6])
        self.assertTrue(log.check('a', '2026-03-02'))
        self.assertTrue(log.check('b', '2026-03-08'))
        log.close()

    def test_uncheck_removes_mark(self):
        '''uncheck returns True when a mark is removed and False when there is none.'''
        log = _run_log()
        self.assertTrue(log.uncheck('run', '2026-03-09'))
        self.assertFalse(log.uncheck('run', '2026-03-09'))
        self.assertTrue(log.check('run', '2026-03-09'))
        log.close()

    def test_leap_day_accepted(self):
        '''2024-02-29 is a valid date and check accepts it on a planned weekday.'''
        log = _log()
        log.add('gym', [3])
        self.assertTrue(log.check('gym', '2024-02-29'))
        log.close()

    def test_invalid_dates_rejected(self):
        '''Malformed or non-calendar dates raise ValueError in check, uncheck, streak and rate.'''
        bad_dates = ['2026-02-30', '2026-02-29', '2026-3-9', '09-03-2026', '2026/03/09', '2026-13-01', '', '2026-03-09 ']
        log = _run_log()
        for bad in bad_dates:
            with self.assertRaises(ValueError):
                log.check('run', bad)
            with self.assertRaises(ValueError):
                log.uncheck('run', bad)
            with self.assertRaises(ValueError):
                log.streak('run', bad)
            with self.assertRaises(ValueError):
                log.rate('run', bad, '2026-03-09')
            with self.assertRaises(ValueError):
                log.rate('run', '2026-03-02', bad)
        log.close()

    def test_unknown_name_raises_key_error(self):
        '''Every method that takes a habit name raises KeyError for an unknown name, except add.'''
        log = _run_log()
        with self.assertRaises(KeyError):
            log.check('nope', '2026-03-02')
        with self.assertRaises(KeyError):
            log.uncheck('nope', '2026-03-02')
        with self.assertRaises(KeyError):
            log.streak('nope', '2026-03-02')
        with self.assertRaises(KeyError):
            log.longest('nope')
        with self.assertRaises(KeyError):
            log.rate('nope', '2026-03-02', '2026-03-09')
        log.close()


class StreakTests(unittest.TestCase):
    def test_streak_example(self):
        '''Example: planned Mon, Wed, Fri and marks 03-02, 03-04, 03-06, 03-09 give streak 4 on 2026-03-11 and 0 on 2026-03-12.'''
        log = _run_log()
        self.assertEqual(log.streak('run', '2026-03-11'), 4)
        self.assertEqual(log.streak('run', '2026-03-12'), 0)
        log.close()

    def test_streak_counts_today_when_done(self):
        '''When today is a planned day that is done, it counts in the streak.'''
        log = _run_log()
        log.check('run', '2026-03-11')
        self.assertEqual(log.streak('run', '2026-03-11'), 5)
        log.close()

    def test_streak_zero_without_marks(self):
        '''A habit with no marks has streak 0.'''
        log = _log()
        log.add('run', [0, 2, 4])
        self.assertEqual(log.streak('run', '2026-03-11'), 0)
        log.close()

    def test_streak_skips_unplanned_days(self):
        "With habit 'run' planned [0, 2, 4] and marks on 2026-03-02 and 2026-03-04, streak('run', '2026-03-04') and streak('run', '2026-03-05') each return an int."
        log = _log()
        log.add('run', [0, 2, 4])
        log.check('run', '2026-03-02')
        log.check('run', '2026-03-04')
        self.assertEqual(log.streak('run', '2026-03-04'), 2)
        self.assertEqual(log.streak('run', '2026-03-05'), 2)
        log.close()

    def test_streak_skips_unmarked_today(self):
        '''A planned today that is not done yet is skipped, so the count starts at the planned day before it.'''
        log = _log()
        log.add('run', [0, 2, 4])
        log.check('run', '2026-03-09')
        self.assertEqual(log.streak('run', '2026-03-11'), 1)
        log.close()

    def test_streak_ignores_marks_after_today(self):
        '''Marks after today are ignored: streak on 2026-03-06 is 3 although 03-09 is marked.'''
        log = _run_log()
        self.assertEqual(log.streak('run', '2026-03-06'), 3)
        log.close()


class LongestTests(unittest.TestCase):
    def test_longest_example(self):
        '''With marks 03-02, 03-04, 03-06, 03-09 on Mon/Wed/Fri, longest is 4.'''
        log = _run_log()
        self.assertEqual(log.longest('run'), 4)
        log.close()

    def test_longest_zero_when_none(self):
        '''longest is 0 when the habit has no done days.'''
        log = _log()
        log.add('run', [0, 2, 4])
        self.assertEqual(log.longest('run'), 0)
        log.close()

    def test_longest_chain_skips_unplanned_days(self):
        "With habit 'run' planned [0, 2, 4] and marks on 2026-03-04 and 2026-03-06, longest('run') returns an int, with the unplanned Thursday between them not breaking the run."
        log = _log()
        log.add('run', [0, 2, 4])
        log.check('run', '2026-03-04')
        log.check('run', '2026-03-06')
        self.assertEqual(log.longest('run'), 2)
        log.close()

    def test_longest_gap_breaks_run(self):
        "With habit 'run' planned [0, 2, 4] and marks on 2026-03-02 and 2026-03-06 (Wednesday 03-04 not done), longest('run') returns an int; a planned day not done breaks the run."
        log = _log()
        log.add('run', [0, 2, 4])
        log.check('run', '2026-03-02')
        log.check('run', '2026-03-06')
        self.assertEqual(log.longest('run'), 1)
        log.close()

    def test_longest_over_history(self):
        "After the standard 'run' marks (Mon/Wed/Fri plan), check('run', '2026-03-13') is called, then longest('run') returns the longest run over all history as an int, not only the latest run."
        log = _run_log()
        log.check('run', '2026-03-13')
        self.assertEqual(log.longest('run'), 4)
        log.close()


class RateTests(unittest.TestCase):
    def test_rate_fraction(self):
        "rate('run', '2026-03-02', '2026-03-11') and rate('run', '2026-03-02', '2026-03-06') return floats (fraction of planned days done, both ends included), not None."
        log = _run_log()
        self.assertAlmostEqual(log.rate('run', '2026-03-02', '2026-03-11'), 0.8)
        self.assertEqual(log.rate('run', '2026-03-02', '2026-03-06'), 1.0)
        log.close()

    def test_rate_single_day_bounds(self):
        '''start equal to end includes that day: a done planned day gives 1.0 and an undone one gives 0.0.'''
        log = _run_log()
        self.assertEqual(log.rate('run', '2026-03-02', '2026-03-02'), 1.0)
        self.assertEqual(log.rate('run', '2026-03-11', '2026-03-11'), 0.0)
        log.close()

    def test_rate_none_without_planned_day(self):
        '''rate is None when no day in the range is planned: 2026-03-03 is a Tuesday.'''
        log = _run_log()
        self.assertIsNone(log.rate('run', '2026-03-03', '2026-03-03'))
        log.close()

    def test_rate_end_before_start_raises(self):
        '''rate with end before start raises ValueError.'''
        log = _run_log()
        with self.assertRaises(ValueError):
            log.rate('run', '2026-03-09', '2026-03-02')
        log.close()

    def test_rate_zero_for_missed_days(self):
        "rate('run', '2026-03-10', '2026-03-13') returns the float 0.0 when every planned day in the range is missed; it returns 0.0, not None."
        log = _run_log()
        self.assertEqual(log.rate('run', '2026-03-10', '2026-03-13'), 0.0)
        log.close()


if __name__ == '__main__':
    unittest.main()
