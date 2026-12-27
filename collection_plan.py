'''Predict container overflow dates and plan daily truck collection routes.

Fill levels are fractions of capacity (0.0 to 1.0); a container overflows when
its fill level reaches 1.0. Arithmetic on fill ratios, volumes and capacities is
performed with fractions.Fraction built from decimal representations, so boundary
comparisons at exactly 1.0 or exactly the truck capacity are exact.
'''

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from fractions import Fraction
from typing import Any

UNASSIGNED = 'unassigned'
_ZERO = Fraction(0)
_FULL = Fraction(1)


def _to_fraction(value: Any, name: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        raise TypeError(f'{name} must be a number, got {type(value).__name__}')
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if not math.isfinite(value):
        raise ValueError(f'{name} must be finite')
    return Fraction(repr(value))


def _check_date(value: Any, name: str) -> None:
    if not isinstance(value, date):
        raise TypeError(f'{name} must be a datetime.date, got {type(value).__name__}')


def _validate_history(history: Any) -> list[tuple[date, Fraction]]:
    records: list[tuple[date, Fraction]] = []
    for item in history:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise TypeError('history items must be (date, fill_ratio) pairs')
        day, fill = item
        _check_date(day, 'history date')
        ratio = _to_fraction(fill, 'fill ratio')
        if ratio < _ZERO or ratio > _FULL:
            raise ValueError('fill ratio must be within 0.0 to 1.0')
        if records and day <= records[-1][0]:
            raise ValueError('history dates must be strictly increasing')
        records.append((day, ratio))
    return records


def _last_emptying_start(records: list[tuple[date, Fraction]]) -> int:
    '''Index of the first reading after the most recent drop in fill level.'''
    start = 0
    for i in range(1, len(records)):
        if records[i][1] < records[i - 1][1]:
            start = i
    return start


def predict_full_date(history: Sequence[tuple[date, float]]) -> date | None:
    '''Return the day the fitted fill trend reaches 1.0, or None if not measurable.

    Only readings taken after the most recent emptying are used. The result is
    the first whole day on which the straight-line fit is at or above 1.0.
    '''
    records = _validate_history(history)
    records = records[_last_emptying_start(records):]
    if len(records) < 2:
        return None
    if records[-1][1] >= _FULL:
        return records[-1][0]

    base = records[0][0]
    xs = [Fraction((day - base).days) for day, _ in records]
    ys = [ratio for _, ratio in records]
    count = Fraction(len(records))
    mean_x = sum(xs, _ZERO) / count
    mean_y = sum(ys, _ZERO) / count
    sxy = sum(((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)), _ZERO)
    sxx = sum(((x - mean_x) ** 2 for x in xs), _ZERO)
    if sxy <= _ZERO or sxx == _ZERO:
        return None

    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    crossing = (_FULL - intercept) / slope
    offset = max(math.ceil(crossing), int(xs[-1]))
    return base + timedelta(days=offset)


def _validate_trucks(trucks: Any) -> list[tuple[str, Fraction]]:
    result: list[tuple[str, Fraction]] = []
    seen: set[str] = set()
    for item in trucks:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise TypeError('trucks must be (truck_id, capacity) tuples')
        truck_id, capacity_value = item
        if not isinstance(truck_id, str):
            raise TypeError('truck id must be a str')
        if truck_id == UNASSIGNED or truck_id in seen:
            raise ValueError(f'invalid or duplicate truck id: {truck_id}')
        capacity = _to_fraction(capacity_value, 'truck capacity')
        if capacity < _ZERO:
            raise ValueError(f'truck capacity must not be negative: {truck_id}')
        seen.add(truck_id)
        result.append((truck_id, capacity))
    return result


def _validate_containers(containers: Any) -> dict[str, tuple[date, Fraction]]:
    info: dict[str, tuple[date, Fraction]] = {}
    for item in containers:
        if not isinstance(item, (tuple, list)) or len(item) != 3:
            raise TypeError('containers must be (id, due_date, volume) tuples')
        container_id, due, volume_value = item
        if not isinstance(container_id, str):
            raise TypeError('container id must be a str')
        if container_id in info:
            raise ValueError(f'duplicate container id: {container_id}')
        _check_date(due, 'container due date')
        volume = _to_fraction(volume_value, 'container volume')
        if volume < _ZERO:
            raise ValueError(f'container volume must not be negative: {container_id}')
        info[container_id] = (due, volume)
    return info


def _pick_truck(remaining: dict[str, Fraction], order: Sequence[str], volume: Fraction) -> str | None:
    '''Truck with the most spare capacity that fits volume; earlier truck wins ties.'''
    candidates = [truck_id for truck_id in order if remaining[truck_id] >= volume]
    if not candidates:
        return None
    return max(candidates, key=lambda truck_id: remaining[truck_id])


def _build_result(
    routes: Mapping[str, list[str]], order: Sequence[str], unassigned: list[str]
) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {truck_id: sorted(routes[truck_id]) for truck_id in order}
    result[UNASSIGNED] = sorted(unassigned)
    return result


def plan_daily_routes(
    containers: Sequence[tuple[str, date, float]],
    trucks: Sequence[tuple[str, float]],
    day: date,
) -> dict[str, list[str]]:
    '''Assign containers to trucks for the route day within truck capacities.

    Containers due on or before ``day`` are overflowing and go to 'unassigned'.
    Containers that fit no truck also go to 'unassigned'.
    '''
    _check_date(day, 'route day')
    truck_list = _validate_trucks(trucks)
    order = [truck_id for truck_id, _ in truck_list]
    remaining = dict(truck_list)
    info = _validate_containers(containers)

    routes: dict[str, list[str]] = {truck_id: [] for truck_id in order}
    unassigned = [cid for cid, (due, _) in info.items() if due <= day]
    pending = sorted(
        ((cid, due, volume) for cid, (due, volume) in info.items() if due > day),
        key=lambda item: (item[1], item[0]),
    )
    for cid, _due, volume in pending:
        truck_id = _pick_truck(remaining, order, volume)
        if truck_id is None:
            unassigned.append(cid)
        else:
            routes[truck_id].append(cid)
            remaining[truck_id] -= volume
    return _build_result(routes, order, unassigned)


def _read_plan(
    plan: Mapping[str, Sequence[str]],
    order: Sequence[str],
    info: Mapping[str, tuple[date, Fraction]],
) -> tuple[dict[str, list[str]], list[str]]:
    if not isinstance(plan, Mapping):
        raise TypeError('plan must be a mapping of truck id to container ids')
    known = set(order)
    routes: dict[str, list[str]] = {truck_id: [] for truck_id in order}
    unassigned: list[str] = []
    for key, value in plan.items():
        if key == UNASSIGNED:
            target = unassigned
        elif key in known:
            target = routes[key]
        else:
            raise ValueError(f'plan refers to unknown truck: {key}')
        for cid in value:
            if cid not in info:
                raise ValueError(f'plan refers to unknown container: {cid}')
            target.append(cid)
    return routes, unassigned


def reassign_on_breakdown(
    plan: Mapping[str, Sequence[str]],
    containers: Sequence[tuple[str, date, float]],
    trucks: Sequence[tuple[str, float]],
    day: date,
    broken_truck: str,
) -> dict[str, list[str]]:
    '''Move a broken truck's containers to other trucks without exceeding capacity.

    Containers that are overflowing on ``day`` or do not fit any other truck are
    placed under 'unassigned'. The input plan is not modified.
    '''
    _check_date(day, 'route day')
    truck_list = _validate_trucks(trucks)
    order = [truck_id for truck_id, _ in truck_list]
    remaining = dict(truck_list)
    if broken_truck not in remaining:
        raise ValueError(f'unknown broken truck: {broken_truck}')
    info = _validate_containers(containers)
    routes, unassigned = _read_plan(plan, order, info)

    moving = sorted(routes[broken_truck], key=lambda cid: (info[cid][0], cid))
    routes[broken_truck] = []
    for truck_id in order:
        load = sum((info[cid][1] for cid in routes[truck_id]), _ZERO)
        remaining[truck_id] -= load

    targets = [truck_id for truck_id in order if truck_id != broken_truck]
    for cid in moving:
        due, volume = info[cid]
        if due <= day:
            unassigned.append(cid)
            continue
        truck_id = _pick_truck(remaining, targets, volume)
        if truck_id is None:
            unassigned.append(cid)
        else:
            routes[truck_id].append(cid)
            remaining[truck_id] -= volume
    return _build_result(routes, order, unassigned)
