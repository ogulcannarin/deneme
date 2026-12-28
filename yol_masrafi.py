from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from decimal import ROUND_HALF_UP, Decimal, localcontext
from typing import Any

_CENT = Decimal("0.01")
_WORK_PRECISION = 50


def _to_decimal(value: Any, label: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(label + " must be a number")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(label + " must be finite")
    if isinstance(value, Decimal) and not value.is_finite():
        raise ValueError(label + " must be finite")
    return Decimal(str(value))


def _validate_stops(stops: Any) -> list[str]:
    if isinstance(stops, (str, bytes)) or not isinstance(stops, Sequence):
        raise ValueError("stops must be a sequence of stop names")
    names = list(stops)
    if len(names) < 2:
        raise ValueError("route must contain at least two stops")
    for name in names:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("stop names must be non-empty strings")
    if len(set(names)) != len(names):
        raise ValueError("duplicate stops are not allowed")
    return names


def _validate_distances(distances: Any, expected_count: int) -> list[Decimal]:
    if isinstance(distances, (str, bytes)) or not isinstance(distances, Sequence):
        raise ValueError("distances must be a sequence of numbers")
    if len(distances) != expected_count:
        raise ValueError("distances must have exactly len(stops) - 1 entries")
    result: list[Decimal] = []
    for value in distances:
        km = _to_decimal(value, "segment distance")
        if km <= 0:
            raise ValueError("segment distances must be strictly positive")
        result.append(km)
    return result


def _validate_passengers(
    passengers: Any, stop_index: Mapping[str, int]
) -> dict[str, tuple[int, int]]:
    if not isinstance(passengers, Mapping):
        raise ValueError("passengers must be a mapping of name to (board, alight)")
    trips: dict[str, tuple[int, int]] = {}
    for name, pair in passengers.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("passenger names must be non-empty strings")
        if isinstance(pair, (str, bytes)) or not isinstance(pair, Sequence) or len(pair) != 2:
            raise ValueError("passenger " + name + " must map to a (board, alight) pair")
        board, alight = pair[0], pair[1]
        if not isinstance(board, str) or board not in stop_index:
            raise ValueError("boarding stop of " + name + " is not on the route")
        if not isinstance(alight, str) or alight not in stop_index:
            raise ValueError("alighting stop of " + name + " is not on the route")
        board_idx = stop_index[board]
        alight_idx = stop_index[alight]
        if alight_idx <= board_idx:
            raise ValueError("alighting stop of " + name + " must be after boarding stop")
        trips[name] = (board_idx, alight_idx)
    return trips


def calculate_shares(
    total_fuel_cost: Any,
    stops: Any,
    distances: Any,
    passengers: Any,
) -> dict[str, float]:
    """Split the trip fuel cost among passengers, segment by segment.

    Each segment's cost is proportional to its kilometres. It is shared equally
    by the passengers aboard that segment only. Segments with nobody aboard
    are not charged to anyone. Each passenger's total is rounded to 2 decimals.
    """
    total = _to_decimal(total_fuel_cost, "total_fuel_cost")
    if total < 0:
        raise ValueError("total_fuel_cost must not be negative")

    names = _validate_stops(stops)
    stop_index = {name: idx for idx, name in enumerate(names)}
    segment_km = _validate_distances(distances, len(names) - 1)

    total_km = sum(segment_km, Decimal(0))
    if total_km <= 0:
        raise ValueError("total route distance must be greater than zero")

    trips = _validate_passengers(passengers, stop_index)
    totals: dict[str, Decimal] = {name: Decimal(0) for name in trips}

    with localcontext() as ctx:
        ctx.prec = _WORK_PRECISION
        for seg_idx, km in enumerate(segment_km):
            seg_cost = total * km / total_km
            aboard = [
                name
                for name, (board_idx, alight_idx) in trips.items()
                if board_idx <= seg_idx < alight_idx
            ]
            if not aboard:
                continue
            share = seg_cost / len(aboard)
            for name in aboard:
                totals[name] += share

        result: dict[str, float] = {}
        for name, amount in totals.items():
            rounded = amount.quantize(_CENT, rounding=ROUND_HALF_UP)
            result[name] = float(rounded)

    return result
