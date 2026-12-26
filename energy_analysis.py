from fractions import Fraction
import math
from typing import Any

HOURS_PER_DAY = 24
THRESHOLD_FACTOR = Fraction(3, 2)


def _validate_reading(value: Any) -> float:
    """Validate one hourly reading and return it as a float.

    Accepts only finite, non-negative real numbers. bool is rejected explicitly.
    Raises ValueError for any other input.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f'reading must be a number, got {value!r}')
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f'reading is too large: {value!r}') from exc
    if not math.isfinite(number) or number < 0:
        raise ValueError(f'reading must be finite and non-negative, got {value!r}')
    return number


def _is_nested(history: Any) -> bool:
    """Report whether history is a list of days (True) or a flat list of readings (False).

    Raises ValueError if history is not a list or tuple, is empty, or mixes
    days with single readings.
    """
    if not isinstance(history, (list, tuple)):
        raise ValueError('history must be a list or tuple')
    if len(history) == 0:
        raise ValueError('history must not be empty')
    kinds = {isinstance(item, (list, tuple)) for item in history}
    if len(kinds) > 1:
        raise ValueError('history mixes days and single readings')
    return kinds.pop()


def _as_days(history: Any) -> list[list[float]]:
    """Normalise history into a list of complete 24-hour days of validated readings.

    Accepts either a list of days or a flat list whose length is a multiple of 24.
    Raises ValueError for ragged days or invalid readings.
    """
    if _is_nested(history):
        days: list[list[float]] = []
        for index, day in enumerate(history):
            if len(day) != HOURS_PER_DAY:
                raise ValueError(
                    f'day {index} must have {HOURS_PER_DAY} readings, got {len(day)}'
                )
            days.append([_validate_reading(value) for value in day])
        return days
    flat = [_validate_reading(value) for value in history]
    if len(flat) % HOURS_PER_DAY != 0:
        raise ValueError(
            f'flat history length must be a multiple of {HOURS_PER_DAY}, got {len(flat)}'
        )
    return [flat[i:i + HOURS_PER_DAY] for i in range(0, len(flat), HOURS_PER_DAY)]


def _as_flat(history: Any) -> list[float]:
    """Normalise history into a flat hourly series of validated readings.

    Accepts a list of days or a flat list. Raises ValueError on invalid input.
    """
    if _is_nested(history):
        return [value for day in _as_days(history) for value in day]
    return [_validate_reading(value) for value in history]


def _exact_mean(values: list[float]) -> Fraction:
    """Return the exact arithmetic mean of values as a Fraction.

    Raises ValueError if values is empty.
    """
    if not values:
        raise ValueError('cannot compute the mean of an empty sequence')
    total = sum((Fraction(value) for value in values), Fraction(0))
    return total / len(values)


def _validate_hour(hour: Any) -> int:
    """Validate an hour-of-day index (0 to 23) and return it.

    Raises ValueError for non-integers, bool, or out-of-range values.
    """
    if isinstance(hour, bool) or not isinstance(hour, int):
        raise ValueError(f'hour index must be an integer, got {hour!r}')
    if not 0 <= hour < HOURS_PER_DAY:
        raise ValueError(f'hour index must be between 0 and 23, got {hour}')
    return hour


def _validate_flat_index(index: Any) -> int:
    """Validate a flat hourly index (non-negative integer) and return it.

    Raises ValueError for non-integers, bool, or negative values.
    """
    if isinstance(index, bool) or not isinstance(index, int):
        raise ValueError(f'anomaly index must be an integer, got {index!r}')
    if index < 0:
        raise ValueError(f'anomaly index must not be negative, got {index}')
    return index


def detect_anomalies(history: Any) -> list[int]:
    """Return the flat hourly indices of anomalous readings in ascending order.

    A reading is anomalous when it is strictly greater than 1.5 times the mean
    of the same hour of day across the other days. The returned index is
    day_index * 24 + hour, i.e. the position within the whole history.
    Returns an empty list when there is fewer than two days.
    """
    days = _as_days(history)
    day_count = len(days)
    if day_count < 2:
        return []
    flagged: set[int] = set()
    for hour in range(HOURS_PER_DAY):
        column = [Fraction(day[hour]) for day in days]
        total = sum(column, Fraction(0))
        for day_index, value in enumerate(column):
            others_mean = (total - value) / (day_count - 1)
            if value > THRESHOLD_FACTOR * others_mean:
                flagged.add(day_index * HOURS_PER_DAY + hour)
    return sorted(flagged)


def forecast_consumption(history: Any, horizon: int) -> list[float]:
    """Forecast the next horizon hourly values.

    Each future hour is the mean of the same hour of day in the history. The
    24-hour pattern cycles for horizons beyond 24. Returns exactly horizon values.
    Raises ValueError for an invalid horizon or fewer than 24 readings.
    """
    if isinstance(horizon, bool) or not isinstance(horizon, int):
        raise ValueError(f'horizon must be an integer, got {horizon!r}')
    if horizon < 0:
        raise ValueError(f'horizon must not be negative, got {horizon}')
    flat = _as_flat(history)
    if len(flat) < HOURS_PER_DAY:
        raise ValueError(
            f'at least {HOURS_PER_DAY} readings are required to forecast, got {len(flat)}'
        )
    hour_means = [
        float(_exact_mean(flat[hour::HOURS_PER_DAY])) for hour in range(HOURS_PER_DAY)
    ]
    start = len(flat)
    return [hour_means[(start + step) % HOURS_PER_DAY] for step in range(horizon)]


def generate_recommendations(history: Any, anomalies: Any) -> list[str]:
    """Return fixed text recommendations for anomalies and peak hours.

    anomalies is a collection of flat hourly indices (as returned by
    detect_anomalies); each is reduced modulo 24 to get its hour of day.
    A peak hour is one whose mean exceeds 1.5 times the overall mean.
    Returns a list of str; empty for flat history with no anomalies and no peaks.
    """
    flat = _as_flat(history)
    if not isinstance(anomalies, (list, tuple, set, frozenset)):
        raise ValueError('anomalies must be a list of hour indices')
    anomaly_hours = {
        _validate_flat_index(index) % HOURS_PER_DAY for index in anomalies
    }

    overall_mean = _exact_mean(flat)
    peak_hours: list[int] = []
    for hour in range(HOURS_PER_DAY):
        values = flat[hour::HOURS_PER_DAY]
        if values and _exact_mean(values) > THRESHOLD_FACTOR * overall_mean:
            peak_hours.append(hour)

    messages: list[str] = []
    for hour in sorted(anomaly_hours):
        messages.append(
            f'Saat {hour:02d}:00 icin olagandisi yuksek tuketim tespit edildi. '
            'Bu saatte gereksiz cihazlari kapatin veya yuksek guclu kullanimi '
            'daha dusuk tarifeli saatlere kaydirin.'
        )
    for hour in peak_hours:
        messages.append(
            f'Saat {hour:02d}:00 gunun zirve tuketim saatidir. '
            'Bu saatte isitma, klima ve camasir gibi yuksek guclu cihazlarin '
            'kullanimini azaltmayi dusunun.'
        )
    return [str(message) for message in messages]
