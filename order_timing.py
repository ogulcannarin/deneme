import math
from datetime import date, timedelta


def order_date(today: date, stock_on_hand: float, daily_demand: float, lead_time_days: float) -> date:
    # Order date = today + floor(stock / demand - lead time), never earlier than today.
    if daily_demand <= 0:
        raise ValueError('daily_demand must be positive')
    if stock_on_hand < 0:
        raise ValueError('stock_on_hand must not be negative')
    if lead_time_days < 0:
        raise ValueError('lead_time_days must not be negative')
    margin = stock_on_hand / daily_demand - lead_time_days
    offset = max(0, math.floor(margin))
    return today + timedelta(days=offset)
