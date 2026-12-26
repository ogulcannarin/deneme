import unittest
from datetime import date, timedelta

from demand_forecast import average_daily_consumption, seasonal_factor, forecast_daily_demand
from order_timing import order_date
from expiry_alerts import ExpiryAlert, check_expiry

TODAY = date(2025, 1, 1)


class AverageConsumptionTests(unittest.TestCase):
    def test_average_uses_last_window_days(self):
        """average_daily_consumption(sales, window_days) averages only the last window_days values: window 3 over 1..10 gives 9.0."""
        self.assertEqual(average_daily_consumption(list(range(1, 11)), 3), 9.0)

    def test_average_over_whole_history(self):
        """With window_days equal to the history length, the average of all daily values is returned: 1..10 gives 5.5."""
        self.assertEqual(average_daily_consumption(list(range(1, 11)), 10), 5.5)

    def test_average_window_of_one_day(self):
        """window_days 1 returns the most recent daily value: 1..10 gives 10.0."""
        self.assertEqual(average_daily_consumption(list(range(1, 11)), 1), 10.0)


class SeasonalFactorTests(unittest.TestCase):
    def test_factor_is_ratio_of_same_period_to_yearly_average(self):
        """seasonal_factor(same_period_sales, yearly_sales) is the mean of same_period_sales divided by the mean of yearly_sales: [20,20] vs [10,10,10,10] gives 2.0."""
        self.assertEqual(seasonal_factor([20, 20], [10, 10, 10, 10]), 2.0)

    def test_factor_below_one_for_quiet_period(self):
        """A quieter same period gives a factor below 1: [5] vs [10, 10] gives 0.5."""
        self.assertEqual(seasonal_factor([5], [10, 10]), 0.5)

    def test_factor_one_when_same_as_average(self):
        """When the same period equals the yearly average the factor is 1.0: [5,5] vs [4,6] gives 1.0."""
        self.assertEqual(seasonal_factor([5, 5], [4, 6]), 1.0)


class DemandForecastTests(unittest.TestCase):
    def test_forecast_default_seasonal_is_one(self):
        """forecast_daily_demand(recent, window_days) with no seasonal argument uses factor 1.0: [4,4,4,4] with window 4 gives 4.0."""
        self.assertEqual(forecast_daily_demand([4, 4, 4, 4], 4), 4.0)

    def test_forecast_multiplies_by_seasonal_factor(self):
        """forecast_daily_demand multiplies the average daily consumption by the seasonal argument: average 4 with seasonal 1.5 gives 6.0."""
        self.assertEqual(forecast_daily_demand([4, 4, 4, 4], 4, seasonal=1.5), 6.0)

    def test_forecast_with_factor_from_earlier_data(self):
        """Combining seasonal_factor([20,20],[10,10,10,10]) = 2.0 with recent [3]*7 over window 7 gives a forecast of 6.0."""
        factor = seasonal_factor([20, 20], [10, 10, 10, 10])
        self.assertEqual(forecast_daily_demand([3] * 7, 7, seasonal=factor), 6.0)


class OrderDateTests(unittest.TestCase):
    def test_order_after_days_left_minus_lead_time(self):
        """order_date(today, stock, demand, lead) is today + floor(stock/demand - lead) days: stock 30, demand 2.0, lead 5 gives today+10."""
        self.assertEqual(order_date(TODAY, 30, 2.0, 5), date(2025, 1, 11))

    def test_lead_time_is_subtracted(self):
        """The same stock and demand with lead time 0 gives today+15, with lead time 5 gives today+10: lead time is subtracted."""
        self.assertEqual(order_date(TODAY, 30, 2.0, 0), TODAY + timedelta(days=15))
        self.assertEqual(order_date(TODAY, 30, 2.0, 5), TODAY + timedelta(days=10))

    def test_fraction_is_rounded_down(self):
        """A fractional number of days is floored: stock 7, demand 2.0, lead 0 gives today+3."""
        self.assertEqual(order_date(TODAY, 7, 2.0, 0), TODAY + timedelta(days=3))

    def test_one_and_a_half_days_gives_one(self):
        """stock 13, demand 2.0, lead 5 gives 6.5-5=1.5 and the order date today+1 (floor, not round)."""
        self.assertEqual(order_date(TODAY, 13, 2.0, 5), TODAY + timedelta(days=1))

    def test_exactly_zero_margin_orders_today(self):
        """stock 10, demand 2.0, lead 5 gives margin 0, so the order date is today."""
        self.assertEqual(order_date(TODAY, 10, 2.0, 5), TODAY)

    def test_negative_margin_orders_today(self):
        """stock 8, demand 2.0, lead 5 gives a negative margin, so the order date is today, never earlier."""
        self.assertEqual(order_date(TODAY, 8, 2.0, 5), TODAY)

    def test_seasonal_forecast_moves_order_earlier(self):
        """With stock 60 and lead 5: forecast demand 4.0 gives today+10, while the seasonal forecast 6.0 (seasonal 1.5) gives today+5."""
        plain = forecast_daily_demand([4, 4, 4, 4], 4)
        seasonal = forecast_daily_demand([4, 4, 4, 4], 4, seasonal=1.5)
        self.assertEqual(order_date(TODAY, 60, plain, 5), TODAY + timedelta(days=10))
        self.assertEqual(order_date(TODAY, 60, seasonal, 5), TODAY + timedelta(days=5))


class ExpiryAlertTests(unittest.TestCase):
    def test_product_expiring_exactly_within_days_is_flagged(self):
        """check_expiry(products, today, within_days) takes (name, expiry_date) tuples; within 3, expiry today+3 gives one ExpiryAlert with product 'milk' and days_left 3."""
        alerts = check_expiry([("milk", TODAY + timedelta(days=3))], TODAY, 3)
        self.assertEqual(len(alerts), 1)
        self.assertIsInstance(alerts[0], ExpiryAlert)
        self.assertEqual(alerts[0].product, "milk")
        self.assertEqual(alerts[0].days_left, 3)

    def test_product_one_day_beyond_limit_not_flagged(self):
        """check_expiry takes a list of (name, expiry_date) tuples; a product expiring within_days+1 days away is not flagged: within 3, expiry today+4 gives an empty list."""
        self.assertEqual(check_expiry([("milk", TODAY + timedelta(days=4))], TODAY, 3), [])

    def test_zero_days_flags_only_today(self):
        """check_expiry takes (name, expiry_date) tuples; within_days 0 flags a product expiring today (days_left 0) and not one expiring tomorrow."""
        products = [("bread", TODAY), ("yogurt", TODAY + timedelta(days=1))]
        alerts = check_expiry(products, TODAY, 0)
        self.assertEqual([(a.product, a.days_left) for a in alerts], [("bread", 0)])

    def test_larger_window_flags_more_products(self):
        """check_expiry takes (name, expiry_date) tuples; within_days 10 flags 'yogurt' expiring 7 days away, as an ExpiryAlert with days_left 7."""
        alerts = check_expiry([("yogurt", TODAY + timedelta(days=7))], TODAY, 10)
        self.assertEqual([(a.product, a.days_left) for a in alerts], [("yogurt", 7)])

    def test_all_products_checked_in_one_call(self):
        """check_expiry takes (name, expiry_date) tuples; one call returns an ExpiryAlert (product = name, days_left) for each flagged product, in input order, and skips the others."""
        products = [
            ("milk", TODAY + timedelta(days=2)),
            ("rice", TODAY + timedelta(days=60)),
            ("bread", TODAY + timedelta(days=1)),
            ("cheese", TODAY + timedelta(days=3)),
        ]
        alerts = check_expiry(products, TODAY, 3)
        self.assertEqual([(a.product, a.days_left) for a in alerts],
                         [("milk", 2), ("bread", 1), ("cheese", 3)])

    def test_no_products_gives_empty_list(self):
        """check_expiry with an empty product list returns an empty list."""
        self.assertEqual(check_expiry([], TODAY, 3), [])

    def test_each_call_produces_alerts_again(self):
        """check_expiry takes (name, expiry_date) tuples; each call produces ExpiryAlerts anew: two calls with the same arguments both give ('milk', 1)."""
        products = [("milk", TODAY + timedelta(days=1))]
        first = check_expiry(products, TODAY, 3)
        second = check_expiry(products, TODAY, 3)
        self.assertEqual([(a.product, a.days_left) for a in first], [("milk", 1)])
        self.assertEqual([(a.product, a.days_left) for a in second], [("milk", 1)])
