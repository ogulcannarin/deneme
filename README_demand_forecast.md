# Smart Market Stock Management

A pure-Python standard-library module for market stock planning.

## Modules

- demand_forecast.py: average_daily_consumption, seasonal_factor, forecast_daily_demand.
- order_timing.py: order_date, which returns the date on which a product should be ordered.
- expiry_alerts.py: ExpiryAlert record and check_expiry, which lists products expiring within a caller-given number of days.

## Behaviour

- average_daily_consumption averages the last window_days values of the sales history.
- seasonal_factor is the mean of same-period sales divided by the mean of yearly sales.
- forecast_daily_demand multiplies the average daily consumption by the seasonal factor (default 1.0).
- order_date returns today + floor(stock / demand - lead time) days, never earlier than today.
- check_expiry is evaluated on each call only; there is no scheduler. Products already expired are included with a negative days_left.

Invalid inputs (empty history, out-of-range windows, non-positive demand, zero yearly mean) raise ValueError.
