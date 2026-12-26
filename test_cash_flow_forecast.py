import datetime
import unittest

from cash_flow_forecast import forecast_cash_flow, find_shortfalls

D = datetime.date
DAY = datetime.timedelta


def none():
    return []


def days_from(start, n):
    return [start + DAY(days=i) for i in range(n)]


class ShapeTest(unittest.TestCase):
    def setUp(self):
        self.start = D(2025, 1, 1)

    def test_returns_90_daily_records(self):
        '''forecast_cash_flow returns exactly 90 daily records, one for each day of the window starting at start_date.'''
        f = forecast_cash_flow(100, self.start, none(), none(), none(), none())
        self.assertEqual(len(f), 90)

    def test_first_record_is_start_date_and_dates_are_consecutive(self):
        '''The first record date equals start_date (the window starts on the run date) and each later date is the day after the previous one.'''
        f = forecast_cash_flow(100, self.start, none(), none(), none(), none())
        self.assertEqual(f[0]['date'], self.start)
        self.assertEqual(f[89]['date'], self.start + DAY(days=89))
        for i in range(1, 90):
            self.assertEqual(f[i]['date'] - f[i - 1]['date'], DAY(days=1))

    def test_record_has_date_inflow_outflow_balance(self):
        '''Each record is a dict with the keys date, inflow, outflow and balance.'''
        f = forecast_cash_flow(100, self.start, none(), none(), none(), none())
        for key in ('date', 'inflow', 'outflow', 'balance'):
            self.assertIn(key, f[0])

    def test_items_outside_window_are_ignored(self):
        "forecast_cash_flow(opening, start_date, incomes, expenses, debts, collections) returns a list of dicts with keys 'date', 'inflow', 'outflow', 'balance'; items dated start+90 days or later are ignored."
        incomes = [(self.start + DAY(days=90), 500)]
        expenses = [(self.start + DAY(days=100), 300)]
        f = forecast_cash_flow(0, self.start, incomes, expenses, none(), none())
        self.assertTrue(all(r['balance'] == 0 for r in f))
        self.assertTrue(all(r['inflow'] == 0 and r['outflow'] == 0 for r in f))

    def test_last_day_of_window_item_is_included(self):
        '''A scheduled collection on start_date + 89 days is included on the last record: inflow 7 and balance 7.'''
        f = forecast_cash_flow(0, self.start, none(), none(), none(), [(self.start + DAY(days=89), 7)])
        self.assertEqual(f[89]['inflow'], 7)
        self.assertEqual(f[89]['balance'], 7)


class ScheduledItemsTest(unittest.TestCase):
    def setUp(self):
        self.start = D(2025, 1, 1)

    def test_income_adds_to_balance_on_its_day(self):
        '''A dated income passed in incomes raises the balance on its day; that day inflow is 50, balance 150, and it stays 150 later.'''
        f = forecast_cash_flow(100, self.start, [(self.start + DAY(days=2), 50)], none(), none(), none())
        self.assertEqual(f[1]['balance'], 100)
        self.assertEqual(f[2]['inflow'], 50)
        self.assertEqual(f[2]['balance'], 150)
        self.assertEqual(f[89]['balance'], 150)

    def test_expense_reduces_balance_on_its_day(self):
        '''A dated expense passed in expenses gives outflow 30 and balance 70 on its day, and the balance stays 70 the next day.'''
        f = forecast_cash_flow(100, self.start, none(), [(self.start, 30)], none(), none())
        self.assertEqual(f[0]['outflow'], 30)
        self.assertEqual(f[0]['balance'], 70)
        self.assertEqual(f[1]['balance'], 70)

    def test_debt_payment_counts_as_outflow(self):
        '''A dated debt payment passed in debts is an outflow of 25 on its day, so the balance there is 75.'''
        f = forecast_cash_flow(100, self.start, none(), none(), [(self.start + DAY(days=1), 25)], none())
        self.assertEqual(f[1]['outflow'], 25)
        self.assertEqual(f[1]['balance'], 75)

    def test_collection_counts_as_inflow(self):
        '''A dated collection passed in collections is an inflow of 40 on its day, so the balance there is 40.'''
        f = forecast_cash_flow(0, self.start, none(), none(), none(), [(self.start + DAY(days=4), 40)])
        self.assertEqual(f[4]['inflow'], 40)
        self.assertEqual(f[4]['balance'], 40)

    def test_same_day_items_add_up(self):
        '''Two incomes of 5 and 7 on the same day give an inflow of 12 on that day.'''
        f = forecast_cash_flow(0, self.start, [(self.start, 5), (self.start, 7)], none(), none(), none())
        self.assertEqual(f[0]['inflow'], 12)
        self.assertEqual(f[0]['balance'], 12)

    def test_opening_balance_is_starting_point(self):
        '''With opening balance 42 and an income of 8 on day 1, the day 1 balance is 50.'''
        f = forecast_cash_flow(42, self.start, [(self.start, 8)], none(), none(), none())
        self.assertEqual(f[0]['balance'], 50)


class ShortfallTest(unittest.TestCase):
    def setUp(self):
        self.start = D(2025, 1, 1)

    def test_negative_balance_day_is_reported(self):
        '''With opening 0, an expense of 10 on day 1 and an income of 10 on day 2, find_shortfalls returns [start_date].'''
        f = forecast_cash_flow(0, self.start, [(self.start + DAY(days=1), 10)], [(self.start, 10)], none(), none())
        self.assertEqual(find_shortfalls(f), [self.start])

    def test_zero_balance_is_not_a_shortfall(self):
        '''A projected balance of exactly 0 is not a payment difficulty: find_shortfalls returns [].'''
        f = forecast_cash_flow(10, self.start, none(), [(self.start, 10)], none(), none())
        self.assertEqual(f[0]['balance'], 0)
        self.assertEqual(find_shortfalls(f), [])

    def test_just_below_zero_is_a_shortfall(self):
        '''With opening 10, an expense of 10.5 on day 1 and an income of 10.5 on day 2, the day 1 balance -0.5 gives [start_date].'''
        f = forecast_cash_flow(10, self.start, [(self.start + DAY(days=1), 10.5)], [(self.start, 10.5)], none(), none())
        self.assertAlmostEqual(f[0]['balance'], -0.5)
        self.assertEqual(find_shortfalls(f), [self.start])

    def test_no_shortfall_gives_empty_list(self):
        '''When no projected balance is below zero, find_shortfalls returns an empty list.'''
        f = forecast_cash_flow(100, self.start, none(), none(), none(), none())
        self.assertEqual(find_shortfalls(f), [])

    def test_shortfall_dates_are_in_date_order_and_recovered_day_is_not_reported(self):
        '''Opening 0, expense 10 on day 2, income 20 on day 4: shortfalls are days 2 and 3 in date order; day 4 (balance 10) is not reported.'''
        expenses = [(self.start + DAY(days=1), 10)]
        incomes = [(self.start + DAY(days=3), 20)]
        f = forecast_cash_flow(0, self.start, incomes, expenses, none(), none())
        self.assertEqual(find_shortfalls(f), [self.start + DAY(days=1), self.start + DAY(days=2)])


class TrendTest(unittest.TestCase):
    def setUp(self):
        self.start = D(2025, 1, 31)

    def test_past_collections_are_extrapolated(self):
        '''Collections of 10 per day on each of the 30 days before start_date project an inflow of 10 per day: day 1 balance 10, last day balance 900.'''
        past = [(self.start - DAY(days=k), 10) for k in range(1, 31)]
        f = forecast_cash_flow(0, self.start, none(), none(), none(), past)
        self.assertAlmostEqual(f[0]['inflow'], 10)
        self.assertAlmostEqual(f[0]['balance'], 10)
        self.assertAlmostEqual(f[89]['balance'], 900)

    def test_past_expenses_are_extrapolated(self):
        '''Expenses of 4 per day on each of the 30 days before start_date project an outflow of 4 per day: day 1 balance 96 from opening 100.'''
        past = [(self.start - DAY(days=k), 4) for k in range(1, 31)]
        f = forecast_cash_flow(100, self.start, none(), past, none(), none())
        self.assertAlmostEqual(f[0]['outflow'], 4)
        self.assertAlmostEqual(f[0]['balance'], 96)

    def test_past_item_exactly_30_days_back_counts_and_31_days_back_does_not(self):
        '''The trend uses the 30 days before start_date: a collection of 30 dated start_date - 30 days gives inflow 1 per day, while one dated start_date - 31 days gives 0.'''
        f_in = forecast_cash_flow(0, self.start, none(), none(), none(), [(self.start - DAY(days=30), 30)])
        f_out = forecast_cash_flow(0, self.start, none(), none(), none(), [(self.start - DAY(days=31), 30)])
        self.assertAlmostEqual(f_in[0]['inflow'], 1)
        self.assertAlmostEqual(f_out[0]['inflow'], 0)

    def test_item_on_start_date_is_not_trend(self):
        '''A collection of 60 dated start_date is a scheduled item only: inflow 60 on day 1 and inflow 0 on day 2.'''
        f = forecast_cash_flow(0, self.start, none(), none(), none(), [(self.start, 60)])
        self.assertAlmostEqual(f[0]['inflow'], 60)
        self.assertAlmostEqual(f[1]['inflow'], 0)

    def test_no_past_data_means_no_extrapolation(self):
        '''With no items at all, every record has zero inflow and outflow and every balance equals the opening balance 100.'''
        f = forecast_cash_flow(100, self.start, none(), none(), none(), none())
        self.assertTrue(all(r['inflow'] == 0 and r['outflow'] == 0 for r in f))
        self.assertTrue(all(r['balance'] == 100 for r in f))

    def test_trend_added_to_scheduled_inflow(self):
        '''With past collections of 10 per day and a scheduled income of 50 on day 2, day 2 inflow is 60 (50 scheduled plus 10 trend).'''
        past = [(self.start - DAY(days=k), 10) for k in range(1, 31)]
        f = forecast_cash_flow(0, self.start, [(self.start + DAY(days=1), 50)], none(), none(), past)
        self.assertAlmostEqual(f[1]['inflow'], 60)


if __name__ == '__main__':
    unittest.main()
