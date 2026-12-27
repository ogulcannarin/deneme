from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Optional, Sequence

_EPSILON = 1e-9


def _to_date(value: Any) -> date:
    """Convert a datetime, date or ISO date string into a date.

    Raises ValueError for a malformed ISO string and TypeError for any other type.
    """
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError('invalid ISO date: ' + repr(value)) from exc
    raise TypeError(
        'expected date or ISO date string, got ' + repr(value) + ' of type ' + type(value).__name__
    )


def _normalize_share(value: Any) -> float:
    """Return a percentage-or-fraction value as a fraction.

    Values above 1 are read as percentages (50 means 50%, i.e. 0.5);
    values up to 1 are already fractions and are kept as they are.
    """
    number = float(value)
    if number > 1:
        return number / 100.0
    return number


def _parse_room_type(name: Any, spec: Any) -> tuple[int, Optional[float]]:
    """Parse one room_types entry into (room_count, base_price_or_None).

    Accepted forms: a positive int room count, or a (room_count, base_price)
    pair where base_price is a non-negative number used when no season covers a night.
    Any other value raises ValueError that shows the received value and its type.
    """
    if isinstance(spec, bool):
        raise ValueError(
            'room count for ' + repr(name) + ' must be a positive integer, got '
            + repr(spec) + ' of type ' + type(spec).__name__
        )
    if isinstance(spec, int):
        if spec <= 0:
            raise ValueError(
                'room count for ' + repr(name) + ' must be a positive integer, got '
                + repr(spec) + ' of type ' + type(spec).__name__
            )
        return spec, None
    if isinstance(spec, tuple) and len(spec) == 2:
        count, base = spec
        if (
            isinstance(count, int)
            and not isinstance(count, bool)
            and count > 0
            and isinstance(base, (int, float))
            and not isinstance(base, bool)
            and base >= 0
        ):
            return count, float(base)
    raise ValueError(
        'room_types entry for ' + repr(name) + ' must be a positive integer room count or a '
        '(count, base_price) pair, got ' + repr(spec) + ' of type ' + type(spec).__name__
    )


@dataclass
class _Reservation:
    """A stored booking with its frozen nightly rates and total amount."""

    reservation_id: int
    room_type: str
    check_in: date
    check_out: date
    nightly_rates: dict[date, float]
    total: float
    cancelled: bool = False


class Hotel:
    """In-memory hotel with per-room-type booking, seasonal and occupancy pricing,
    cancellation penalties and monthly revenue reporting.
    """

    def __init__(
        self,
        room_types: dict[str, Any],
        seasons: Sequence[tuple[Any, Any, Any]],
        occupancy_bands: Sequence[tuple[float, float]],
        penalty_bands: Sequence[tuple[int, float]],
    ) -> None:
        """Create a hotel.

        room_types: {name: room_count} or {name: (room_count, base_price)}.
        seasons: list of (first_day, last_day, prices), both days inclusive, where
            prices is either {room_type: price} or a number used as a multiplier
            applied to each room type's base price.
        occupancy_bands: list of (occupancy_share, extra_share). Values above 1 are
            read as percentages (50 -> 0.5).
        penalty_bands: list of (min_days_remaining, penalty_share). Values above 1 are
            read as percentages (60 -> 0.6).
        Raises ValueError for invalid configuration.
        """
        if not room_types:
            raise ValueError('at least one room type is required')
        self._room_counts: dict[str, int] = {}
        self._base_prices: dict[str, float] = {}
        for name, spec in room_types.items():
            count, base = _parse_room_type(name, spec)
            self._room_counts[name] = count
            if base is not None:
                self._base_prices[name] = base

        # Each season entry: (start, end, per_type_prices, multiplier_or_None).
        self._seasons: list[tuple[date, date, dict[str, float], Optional[float]]] = []
        for start, end, rates in seasons:
            start_date = _to_date(start)
            end_date = _to_date(end)
            if end_date < start_date:
                raise ValueError('season end must not be before season start')
            if isinstance(rates, bool):
                raise ValueError('season price must be a dict or a number, got bool')
            if isinstance(rates, dict):
                self._seasons.append((start_date, end_date, dict(rates), None))
            elif isinstance(rates, (int, float)):
                multiplier = float(rates)
                if multiplier < 0:
                    raise ValueError('season multiplier must not be negative')
                self._seasons.append((start_date, end_date, {}, multiplier))
            else:
                raise ValueError(
                    'season price must be a dict of room type prices or a number multiplier, got '
                    + repr(rates) + ' of type ' + type(rates).__name__
                )

        self._occupancy_bands: list[tuple[float, float]] = sorted(
            (
                (_normalize_share(share), _normalize_share(increase))
                for share, increase in occupancy_bands
            ),
            key=lambda band: band[0],
            reverse=True,
        )

        self._penalty_bands: list[tuple[int, float]] = sorted(
            ((int(days), _normalize_share(fraction)) for days, fraction in penalty_bands),
            key=lambda band: band[0],
            reverse=True,
        )
        if not self._penalty_bands:
            raise ValueError('at least one penalty band is required')

        self._occupied: dict[tuple[str, date], int] = {}
        self._reservations: dict[int, _Reservation] = {}
        self._penalties: list[tuple[date, float]] = []
        self._next_id: int = 1

    def _check_room_type(self, room_type: str) -> None:
        """Raise ValueError if the room type is not configured in this hotel."""
        if room_type not in self._room_counts:
            raise ValueError('unknown room type: ' + repr(room_type))

    @staticmethod
    def _nights(check_in: date, check_out: date) -> list[date]:
        """Return the nights from check_in up to but not including check_out."""
        count = (check_out - check_in).days
        return [check_in + timedelta(days=offset) for offset in range(count)]

    def _season_rate(self, room_type: str, night: date) -> float:
        """Return the seasonal base price for a room type on a night.

        A price-dict season gives the room type's price directly. A multiplier season
        applies the multiplier to the room type's base price, which must be configured.
        Falls back to the room type's base price when no season covers the night;
        raises ValueError otherwise.
        """
        for start, end, rates, multiplier in self._seasons:
            if start <= night <= end:
                if multiplier is not None:
                    if room_type not in self._base_prices:
                        raise ValueError(
                            'season multiplier needs a base price for ' + repr(room_type)
                            + ' in room_types as (count, base_price)'
                        )
                    return self._base_prices[room_type] * multiplier
                if room_type in rates:
                    return float(rates[room_type])
        if room_type in self._base_prices:
            return self._base_prices[room_type]
        raise ValueError('no season rate for ' + repr(room_type) + ' on ' + night.isoformat())

    def _occupancy_multiplier(self, room_type: str, night: date) -> float:
        """Return 1 plus the extra share of the highest occupancy band reached.

        Occupancy is measured for the given room type only.
        """
        booked = self._occupied.get((room_type, night), 0)
        share = booked / self._room_counts[room_type]
        increase = 0.0
        for min_share, band_increase in self._occupancy_bands:
            if share + _EPSILON >= min_share:
                increase = band_increase
                break
        return 1.0 + increase

    def _rate_for_night(self, room_type: str, night: date) -> float:
        """Return the current nightly rate: seasonal base times occupancy multiplier."""
        base = self._season_rate(room_type, night)
        multiplier = self._occupancy_multiplier(room_type, night)
        return round(base * multiplier, 2)

    def _penalty_fraction(self, remaining_days: int) -> float:
        """Return the penalty share for the given remaining days.

        Uses the first band whose minimum days the remaining days reach; zero or
        negative remaining days use the last band.
        """
        for min_days, fraction in self._penalty_bands:
            if remaining_days >= min_days:
                return fraction
        return self._penalty_bands[-1][1]

    def nightly_rate(self, room_type: str, night: Any) -> float:
        """Return the nightly rate of a room type on a night as a float.

        Raises ValueError for an unknown room type.
        """
        self._check_room_type(room_type)
        night_date = _to_date(night)
        return self._rate_for_night(room_type, night_date)

    def book(self, room_type: str, check_in: Any, check_out: Any) -> int:
        """Book a room type for the nights from check_in up to check_out.

        Returns the new reservation id (int). Raises ValueError if the room type is
        unknown, check_out is not after check_in, or any night is full; in that case
        no state is changed.
        """
        self._check_room_type(room_type)
        start = _to_date(check_in)
        end = _to_date(check_out)
        if end <= start:
            raise ValueError('check-out must be after check-in')

        nights = self._nights(start, end)
        capacity = self._room_counts[room_type]
        rates: dict[date, float] = {}
        for night in nights:
            if self._occupied.get((room_type, night), 0) >= capacity:
                raise ValueError('no free ' + room_type + ' room on ' + night.isoformat())
            rates[night] = self._rate_for_night(room_type, night)

        for night in nights:
            key = (room_type, night)
            self._occupied[key] = self._occupied.get(key, 0) + 1

        reservation_id = self._next_id
        self._next_id += 1
        self._reservations[reservation_id] = _Reservation(
            reservation_id=reservation_id,
            room_type=room_type,
            check_in=start,
            check_out=end,
            nightly_rates=rates,
            total=round(sum(rates.values()), 2),
        )
        return reservation_id

    def cancel(self, reservation_id: int, cancel_date: Any) -> float:
        """Cancel a reservation and return the penalty amount as a float.

        The penalty is the band share times the total booked amount, recorded as
        revenue in the cancellation month. Frees the reserved nights. Raises KeyError
        for an unknown id and ValueError if it was already cancelled.
        """
        reservation: Optional[_Reservation] = self._reservations.get(reservation_id)
        if reservation is None:
            raise KeyError('unknown reservation id: ' + repr(reservation_id))
        if reservation.cancelled:
            raise ValueError('reservation already cancelled: ' + repr(reservation_id))

        cancelled_on = _to_date(cancel_date)
        remaining_days = (reservation.check_in - cancelled_on).days
        fraction = self._penalty_fraction(remaining_days)
        penalty = round(reservation.total * fraction, 2)

        for night in reservation.nightly_rates:
            key = (reservation.room_type, night)
            remaining = self._occupied.get(key, 0) - 1
            if remaining > 0:
                self._occupied[key] = remaining
            else:
                self._occupied.pop(key, None)

        reservation.cancelled = True
        self._penalties.append((cancelled_on, penalty))
        return penalty

    def monthly_revenue(self, year: int, month: int) -> float:
        """Return revenue for a month: rates of stayed nights in that month plus
        cancellation penalties recorded in that month. Cancelled nights are excluded.

        Raises TypeError for a non-int month and ValueError for a month outside 1..12.
        """
        if isinstance(month, bool) or not isinstance(month, int):
            raise TypeError('month must be an integer')
        if month < 1 or month > 12:
            raise ValueError('month must be between 1 and 12')

        total = 0.0
        for reservation in self._reservations.values():
            if reservation.cancelled:
                continue
            for night, rate in reservation.nightly_rates.items():
                if night.year == year and night.month == month:
                    total += rate

        for penalty_date, penalty in self._penalties:
            if penalty_date.year == year and penalty_date.month == month:
                total += penalty

        return round(total, 2)
