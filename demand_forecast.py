from collections.abc import Sequence


def _mean(values: Sequence[float]) -> float:
    if len(values) == 0:
        raise ValueError('values must not be empty')
    return float(sum(values)) / len(values)


def average_daily_consumption(daily_sales: Sequence[float], window_days: int) -> float:
    # Averages only the last window_days values of the history.
    if isinstance(window_days, bool) or not isinstance(window_days, int):
        raise TypeError('window_days must be an int')
    history = list(daily_sales)
    if len(history) == 0:
        raise ValueError('daily_sales must not be empty')
    if window_days < 1 or window_days > len(history):
        raise ValueError('window_days must be between 1 and the history length')
    return _mean(history[-window_days:])


def seasonal_factor(same_period_sales: Sequence[float], yearly_sales: Sequence[float]) -> float:
    # Ratio of the same-period mean to the yearly mean.
    same_mean = _mean(list(same_period_sales))
    yearly_mean = _mean(list(yearly_sales))
    if yearly_mean == 0:
        raise ValueError('yearly sales mean must not be zero')
    return same_mean / yearly_mean


def forecast_daily_demand(recent_sales: Sequence[float], window_days: int, seasonal: float = 1.0) -> float:
    # Average daily consumption scaled by the seasonal factor.
    if seasonal < 0:
        raise ValueError('seasonal factor must not be negative')
    average = average_daily_consumption(recent_sales, window_days)
    return average * float(seasonal)
