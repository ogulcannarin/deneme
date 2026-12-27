'''Milk cooperative bookkeeping: deliveries, tank capacities and monthly producer payments.'''

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import Union

_EPSILON = 1e-9

DayLike = Union[date, datetime, str]


def _check_number(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f'{name} must be a number')
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f'{name} must be finite')
    return number


def _to_date(value: object) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f'day must be an ISO date string, got {value!r}') from exc
    raise TypeError('day must be a date, datetime or ISO date string')


@dataclass(frozen=True)
class Delivery:
    '''An accepted milk delivery.'''

    producer_id: str
    day: DayLike
    tank: str
    liters: float
    fat_percent: float
    price: float
    calendar_date: date


class Cooperative:
    '''Tracks milk deliveries, per-tank contents and producer payments.'''

    def __init__(
        self,
        tank_capacities: Mapping[str, float],
        base_price_per_liter: float,
        reference_fat_percent: float,
        minimum_fat_percent: float,
    ) -> None:
        base = _check_number('base_price_per_liter', base_price_per_liter)
        if base <= 0:
            raise ValueError('base_price_per_liter must be positive')
        reference = _check_number('reference_fat_percent', reference_fat_percent)
        if reference <= 0:
            raise ValueError('reference_fat_percent must be positive')
        minimum = _check_number('minimum_fat_percent', minimum_fat_percent)
        if minimum < 0:
            raise ValueError('minimum_fat_percent must not be negative')

        capacities: dict[str, float] = {}
        for tank, capacity in tank_capacities.items():
            value = _check_number(f'capacity of tank {tank!r}', capacity)
            if value <= 0:
                raise ValueError(f'capacity of tank {tank!r} must be positive')
            capacities[tank] = value
        if not capacities:
            raise ValueError('at least one tank is required')

        self._base_price = base
        self._reference_fat = reference
        self._minimum_fat = minimum
        self._capacities = capacities
        self._contents: dict[str, float] = {tank: 0.0 for tank in capacities}
        self._deliveries: list[Delivery] = []

    def _validate_liters(self, liters: object) -> float:
        value = _check_number('liters', liters)
        if value <= 0:
            raise ValueError('liters must be positive')
        return value

    def _validate_fat(self, fat_percent: object) -> float:
        value = _check_number('fat_percent', fat_percent)
        if value < self._minimum_fat:
            raise ValueError(
                f'fat_percent {value} is below the minimum {self._minimum_fat}'
            )
        return value

    def _validate_tank(self, tank: object) -> str:
        if not isinstance(tank, str) or tank not in self._capacities:
            raise ValueError(f'unknown tank {tank!r}')
        return tank

    def price_for(self, liters: float, fat_percent: float) -> float:
        '''Return base price * (fat_percent / reference fat) * liters.'''
        valid_liters = self._validate_liters(liters)
        valid_fat = self._validate_fat(fat_percent)
        return self._base_price * (valid_fat / self._reference_fat) * valid_liters

    def record_delivery(
        self,
        producer_id: str,
        day: DayLike,
        tank: str,
        liters: float,
        fat_percent: float,
    ) -> Delivery:
        if not isinstance(producer_id, str):
            raise TypeError('producer_id must be a string')
        if not producer_id:
            raise ValueError('producer_id must not be empty')
        calendar_date = _to_date(day)
        valid_tank = self._validate_tank(tank)
        valid_liters = self._validate_liters(liters)
        valid_fat = self._validate_fat(fat_percent)
        price = self.price_for(valid_liters, valid_fat)

        new_content = self._contents[valid_tank] + valid_liters
        if new_content > self._capacities[valid_tank] + _EPSILON:
            raise ValueError(
                f'delivery of {valid_liters} L exceeds the capacity of tank {valid_tank!r}'
            )

        delivery = Delivery(
            producer_id=producer_id,
            day=day,
            tank=valid_tank,
            liters=valid_liters,
            fat_percent=valid_fat,
            price=price,
            calendar_date=calendar_date,
        )
        self._contents[valid_tank] = new_content
        self._deliveries.append(delivery)
        return delivery

    def stored_amount(self, tank: str) -> float:
        valid_tank = self._validate_tank(tank)
        return float(self._contents[valid_tank])

    def empty_tank(self, tank: str) -> None:
        valid_tank = self._validate_tank(tank)
        self._contents[valid_tank] = 0.0

    def deliveries(self) -> tuple[Delivery, ...]:
        return tuple(self._deliveries)

    def monthly_payments(self, year: int, month: int) -> dict[str, float]:
        if isinstance(year, bool) or not isinstance(year, int):
            raise TypeError('year must be an integer')
        if isinstance(month, bool) or not isinstance(month, int):
            raise TypeError('month must be an integer')
        if not 1 <= month <= 12:
            raise ValueError('month must be between 1 and 12')

        payments: dict[str, float] = {}
        for delivery in self._deliveries:
            when = delivery.calendar_date
            if when.year == year and when.month == month:
                payments[delivery.producer_id] = (
                    payments.get(delivery.producer_id, 0.0) + delivery.price
                )
        return {producer: float(total) for producer, total in payments.items()}
