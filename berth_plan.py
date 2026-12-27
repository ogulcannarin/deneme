"""Berth planning library: placement by length, depth and shared crane capacity, plus waiting fees."""

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

_EPS = 1e-9


def _require_positive(value: Any, label: str) -> None:
    if not value > 0:
        raise ValueError(f'{label} must be positive, got {value!r}')


def _require_non_negative(value: Any, label: str) -> None:
    if not value >= 0:
        raise ValueError(f'{label} must be non-negative, got {value!r}')


@dataclass(frozen=True)
class Berth:
    name: str
    length: float
    depth: float
    crane_capacity: float

    def __post_init__(self) -> None:
        _require_positive(self.length, 'length')
        _require_positive(self.depth, 'depth')
        _require_positive(self.crane_capacity, 'crane_capacity')


@dataclass(frozen=True)
class Ship:
    ship_id: str
    length: float
    required_depth: float
    cargo: float
    arrival: float

    def __post_init__(self) -> None:
        _require_non_negative(self.length, 'length')
        _require_non_negative(self.required_depth, 'required_depth')
        _require_non_negative(self.cargo, 'cargo')
        _require_non_negative(self.arrival, 'arrival')


@dataclass
class _Record:
    ship: Ship
    arrival: float
    planned_start: float
    berth: Optional[str]
    start: Optional[float]


class Planner:
    """Assigns ships to berths and tracks the current plan.

    Berths are considered in the order they were given. Capacity is shared per berth
    and per period, where period = floor(start hour).
    """

    def __init__(self, berths: List[Berth], fee_per_hour: float) -> None:
        _require_non_negative(fee_per_hour, 'fee_per_hour')
        self._fee_per_hour = fee_per_hour
        self._berths: Dict[str, Berth] = {}
        for berth in berths:
            if berth.name in self._berths:
                raise ValueError(f'duplicate berth name {berth.name!r}')
            self._berths[berth.name] = berth
        self._records: Dict[str, _Record] = {}

    def _period_load(self, berth_name: str, period: int, exclude_id: Optional[str] = None) -> float:
        total = 0.0
        for rec in self._records.values():
            if rec.berth != berth_name or rec.start is None:
                continue
            if exclude_id is not None and rec.ship.ship_id == exclude_id:
                continue
            if math.floor(rec.start) == period:
                total += rec.ship.cargo
        return total

    @staticmethod
    def _entry(rec: _Record) -> Dict[str, Any]:
        return {
            'ship_id': rec.ship.ship_id,
            'berth': rec.berth,
            'arrival': rec.arrival,
            'start': rec.start,
            'unplaced': rec.berth is None,
        }

    def assign(self, ship: Ship) -> Dict[str, Any]:
        if ship.ship_id in self._records:
            raise ValueError(f'ship {ship.ship_id!r} is already in the plan')
        period = math.floor(ship.arrival)
        chosen: Optional[str] = None
        for berth in self._berths.values():
            if berth.length < ship.length or berth.depth < ship.required_depth:
                continue
            load = self._period_load(berth.name, period)
            if load + ship.cargo > berth.crane_capacity + _EPS:
                continue
            chosen = berth.name
            break
        rec = _Record(
            ship=ship,
            arrival=ship.arrival,
            planned_start=ship.arrival,
            berth=chosen,
            start=ship.arrival if chosen is not None else None,
        )
        self._records[ship.ship_id] = rec
        return self._entry(rec)

    def update_arrival(self, ship_id: str, new_arrival: float) -> Dict[str, Any]:
        rec = self._records.get(ship_id)
        if rec is None:
            raise KeyError(ship_id)
        _require_non_negative(new_arrival, 'new_arrival')
        if rec.berth is None:
            rec.arrival = new_arrival
            return self._entry(rec)
        new_start = max(new_arrival, rec.planned_start)
        berth = self._berths[rec.berth]
        load = self._period_load(berth.name, math.floor(new_start), exclude_id=ship_id)
        if load + rec.ship.cargo > berth.crane_capacity + _EPS:
            raise ValueError(
                f'capacity of berth {berth.name!r} exceeded in period {math.floor(new_start)}'
            )
        rec.arrival = new_arrival
        rec.start = new_start
        return self._entry(rec)

    def waiting_fee(self, ship_id: str) -> float:
        rec = self._records.get(ship_id)
        if rec is None:
            raise KeyError(ship_id)
        if rec.berth is None or rec.start is None:
            return 0.0
        waited = max(0.0, rec.start - rec.arrival)
        return waited * self._fee_per_hour

    def plan(self) -> List[Dict[str, Any]]:
        return [self._entry(rec) for rec in self._records.values()]
