import math
from typing import Any


def _to_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + ' must be a number, got ' + repr(value))
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(name + ' must be finite, got ' + repr(value))
    return number


def _parse_month(month: Any) -> tuple[int, int]:
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise ValueError('month must be formatted as YYYY-MM, got ' + repr(month))
    year_part = month[:4]
    month_part = month[5:]
    if not (year_part.isdecimal() and month_part.isdecimal()):
        raise ValueError('month must be formatted as YYYY-MM, got ' + repr(month))
    month_number = int(month_part)
    if not 1 <= month_number <= 12:
        raise ValueError('month number out of range in ' + repr(month))
    return int(year_part), month_number


def _validate_tiers(tiers: Any) -> list[tuple[float | None, float]]:
    if not isinstance(tiers, (list, tuple)) or len(tiers) == 0:
        raise ValueError('tiers must be a non-empty list of (upper, price) pairs')
    checked: list[tuple[float | None, float]] = []
    lower = 0.0
    last_index = len(tiers) - 1
    for index, tier in enumerate(tiers):
        if not isinstance(tier, (list, tuple)) or len(tier) != 2:
            raise ValueError('each tier must be an (upper, price) pair, got ' + repr(tier))
        upper, price = tier
        price_value = _to_number(price, 'tier price')
        if price_value < 0:
            raise ValueError('tier price must not be negative')
        if index == last_index:
            if upper is not None:
                raise ValueError('the last tier must have upper None')
            checked.append((None, price_value))
        else:
            if upper is None:
                raise ValueError('only the last tier may have upper None')
            upper_value = _to_number(upper, 'tier upper')
            if upper_value <= lower:
                raise ValueError('tier upper limits must be positive and strictly ascending')
            checked.append((upper_value, price_value))
            lower = upper_value
    return checked


def _tier_amount(consumption: float, tiers: list[tuple[float | None, float]]) -> float:
    amount = 0.0
    lower = 0.0
    for upper, price in tiers:
        if consumption <= lower:
            break
        top = consumption if upper is None else min(consumption, upper)
        amount += (top - lower) * price
        if upper is None:
            break
        lower = upper
    return amount


def compute_bills(readings: Any, tiers: Any) -> list[tuple[str, float | None, float | None]]:
    '''Compute (month, consumption, amount) for each input month, in order.

    readings: list of (month 'YYYY-MM', reading float or None, meter serial str).
    tiers: list of (cumulative monthly m3 upper limit or None, price per m3).
    '''
    tier_list = _validate_tiers(tiers)
    if not isinstance(readings, (list, tuple)):
        raise ValueError('readings must be a list of (month, reading, meter) entries')

    results: list[tuple[str, float | None, float | None]] = []
    previous_key: tuple[int, int] | None = None
    meter: str | None = None
    last: float | None = None
    prev: float | None = None
    carry = 0.0
    replacing = False

    for entry in readings:
        if isinstance(entry, (str, bytes)) or not isinstance(entry, (list, tuple)) or len(entry) != 3:
            raise ValueError('each reading must be a (month, reading, meter) entry, got ' + repr(entry))
        month, reading, serial = entry
        key = _parse_month(month)
        if previous_key is not None and key <= previous_key:
            raise ValueError('months must be strictly ascending, got ' + repr(month))
        previous_key = key
        if not isinstance(serial, str) or serial.strip() == '':
            raise ValueError('meter serial must be a non-empty string')

        if meter is None:
            meter = serial
        elif serial != meter:
            if last is not None:
                carry = (last - prev) if prev is not None else 0.0
            meter = serial
            last = None
            prev = None
            replacing = True

        if reading is None:
            results.append((month, None, None))
            continue

        value = _to_number(reading, 'reading')
        if value < 0:
            raise ValueError('meter reading must not be negative, got ' + repr(reading))

        consumption: float | None
        if replacing:
            consumption = carry + value
            carry = 0.0
            replacing = False
            last = value
            prev = None
        elif last is None:
            consumption = None
            last = value
            prev = None
        else:
            if value < last:
                raise ValueError('reading ' + repr(reading) + ' is lower than the previous reading ' + repr(last) + ' on the same meter')
            consumption = value - last
            prev = last
            last = value

        amount = None if consumption is None else _tier_amount(consumption, tier_list)
        results.append((month, consumption, amount))

    return results
