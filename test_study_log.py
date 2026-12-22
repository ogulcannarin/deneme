import datetime
import unittest
import uuid

from study_log import StudyLog
from program_runner import run_program


def new_path():
    return '/tmp/study_' + uuid.uuid4().hex + '.db'


class LibraryTests(unittest.TestCase):
    def test_session_stored_under_its_monday(self):
        '''add_session stores a session; weekly_report maps the Monday date of its ISO week to a dict of course to total hours.'''
        log = StudyLog(new_path())
        log.add_session('Math', 2, datetime.date(2024, 3, 6))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 2}})

    def test_course_sum_in_same_week(self):
        '''Two sessions of the same course in one week give one total: 1.5 + 2 gives 3.5 under that week's Monday.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1.5, datetime.date(2024, 3, 4))
        log.add_session('Math', 2, datetime.date(2024, 3, 6))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 3.5}})

    def test_fractional_hours_kept(self):
        '''A session with 1.5 hours is stored and reported as 1.5 hours.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1.5, datetime.date(2024, 3, 4))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 1.5}})

    def test_multi_word_course_name(self):
        '''A course name of several words such as Linear Algebra is stored and reported unchanged.'''
        log = StudyLog(new_path())
        log.add_session('Linear Algebra', 2, datetime.date(2024, 3, 4))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Linear Algebra': 2}})

    def test_sunday_belongs_to_monday_week(self):
        '''A session on Sunday 2024-03-10 is counted in the week whose key is Monday 2024-03-04.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1, datetime.date(2024, 3, 10))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 1}})

    def test_next_monday_starts_new_week(self):
        '''A session on Monday 2024-03-11 is in a separate week keyed 2024-03-11, not in the week of 2024-03-04.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1, datetime.date(2024, 3, 10))
        log.add_session('Math', 2, datetime.date(2024, 3, 11))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 1}, datetime.date(2024, 3, 11): {'Math': 2}})

    def test_every_week_with_records_listed(self):
        '''weekly_report has one key for every week that has sessions, each with its own course totals.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1, datetime.date(2024, 3, 4))
        log.add_session('Physics', 3, datetime.date(2024, 3, 20))
        report = log.weekly_report()
        self.assertEqual(report, {datetime.date(2024, 3, 4): {'Math': 1}, datetime.date(2024, 3, 18): {'Physics': 3}})

    def test_courses_of_one_week_together(self):
        '''All courses with sessions in the same week appear together under that week's key, each with its own total.'''
        log = StudyLog(new_path())
        log.add_session('Math', 1, datetime.date(2024, 3, 4))
        log.add_session('Physics', 2.5, datetime.date(2024, 3, 5))
        self.assertEqual(log.weekly_report(), {datetime.date(2024, 3, 4): {'Math': 1, 'Physics': 2.5}})

    def test_empty_log_has_no_weeks(self):
        '''A log with no sessions gives a weekly_report with no weeks at all.'''
        self.assertEqual(StudyLog(new_path()).weekly_report(), {})

    def test_default_day_is_today(self):
        '''add_session without a day records the session for today, so its week key is the Monday of the current week.'''
        today = datetime.date.today()
        monday = today - datetime.timedelta(days=today.weekday())
        log = StudyLog(new_path())
        log.add_session('Math', 1)
        self.assertEqual(log.weekly_report(), {monday: {'Math': 1}})

    def test_sessions_kept_in_file(self):
        '''Sessions written by one StudyLog object are still reported by a new StudyLog object opened on the same file.'''
        path = new_path()
        StudyLog(path).add_session('Math', 1.5, datetime.date(2024, 3, 4))
        self.assertEqual(StudyLog(path).weekly_report(), {datetime.date(2024, 3, 4): {'Math': 1.5}})


class ProgramTests(unittest.TestCase):
    def test_report_shows_weekly_course_totals(self):
        '''Typed add lines and report show the line Week of 2024-03-04 and the total line Math: 3.5 hours for two Math sessions in that week.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Math 1.5 2024-03-04\nadd Math 2 2024-03-06\nreport\nquit\n', shows=['Week of 2024-03-04', 'Math: 3.5 hours'])

    def test_sessions_survive_restart(self):
        '''After the program is closed and started again on the same database, report still shows Linear Algebra: 1.5 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Linear Algebra 1.5 2024-03-04\nquit\n')
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='report\nquit\n', shows=['Linear Algebra: 1.5 hours'])

    def test_multi_word_course_in_program(self):
        '''A typed add line with the course Linear Algebra and a date is accepted and report shows Linear Algebra: 2 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Linear Algebra 2 2024-03-04\nreport\nquit\n', shows=['Linear Algebra: 2 hours'])

    def test_fractional_sum_in_program(self):
        '''Hours 1.5 and 1 added to Math in one week are shown as the total Math: 2.5 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Math 1.5 2024-03-04\nadd Math 1 2024-03-05\nreport\nquit\n', shows=['Math: 2.5 hours'])

    def test_every_week_listed_in_program(self):
        '''Sessions in two weeks show the headers Week of 2024-03-04 and Week of 2024-03-11, with Math: 1 hours and Physics: 2 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Math 1 2024-03-04\nadd Physics 2 2024-03-11\nreport\nquit\n', shows=['Week of 2024-03-04', 'Week of 2024-03-11', 'Math: 1 hours', 'Physics: 2 hours'])

    def test_courses_of_one_week_together_in_program(self):
        '''Math and Physics sessions in the same week are both shown in the report with their own totals: Math: 1 hours and Physics: 2 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Math 1 2024-03-04\nadd Physics 2 2024-03-05\nreport\nquit\n', shows=['Math: 1 hours', 'Physics: 2 hours'])

    def test_add_without_date_is_today(self):
        '''An add line without a date token records the session for today, so report shows Math: 1 hours.'''
        run_program(self, 'study_tracker.py', args=['log.db'], stdin='add Math 1\nreport\nquit\n', shows=['Math: 1 hours'])
