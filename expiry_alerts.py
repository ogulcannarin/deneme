from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class ExpiryAlert:
    product: str
    days_left: int


def _as_date(value: date | datetime) -> date:
    if isinstance(value, datetime):
        return value.date()
    return value


def check_expiry(
    products: Sequence[tuple[str, date]],
    today: date,
    within_days: int,
) -> list[ExpiryAlert]:
    # Returns fresh alerts on every call, in input order. Already expired products
    # have negative days_left and are flagged as well.
    if isinstance(within_days, bool) or not isinstance(within_days, int):
        raise TypeError('within_days must be an int')
    if within_days < 0:
        raise ValueError('within_days must not be negative')
    today_date = _as_date(today)
    alerts: list[ExpiryAlert] = []
    for name, expiry in products:
        days_left = (_as_date(expiry) - today_date).days
        if days_left <= within_days:
            alerts.append(ExpiryAlert(product=name, days_left=days_left))
    return alerts
