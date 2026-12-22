'''Pure conversion functions for length, weight and temperature units.

Unit codes:
- length: mm, cm, m, km, in, ft, mi (the mile code is 'mi', not 'mil')
- weight: g, kg, oz, lb
- temperature: C, F, K

Conversions work only between units of the same category.
'''

import math
from typing import Final

LENGTH_UNITS: Final[dict[str, float]] = {
    'mm': 0.001,
    'cm': 0.01,
    'm': 1.0,
    'km': 1000.0,
    'in': 0.0254,
    'ft': 0.3048,
    'mi': 1609.344,
}

WEIGHT_UNITS: Final[dict[str, float]] = {
    'g': 0.001,
    'kg': 1.0,
    'oz': 0.028349523125,
    'lb': 0.45359237,
}

TEMPERATURE_UNITS: Final[tuple[str, ...]] = ('C', 'F', 'K')

ABSOLUTE_ZERO_C: Final[float] = -273.15
_EPSILON: Final[float] = 1e-9

_CATEGORY_UNITS: Final[dict[str, tuple[str, ...]]] = {
    'length': tuple(LENGTH_UNITS),
    'weight': tuple(WEIGHT_UNITS),
    'temperature': TEMPERATURE_UNITS,
}


def unit_category(unit: str) -> str | None:
    '''Return the category name that owns the unit, or None if unknown.'''
    for category, units in _CATEGORY_UNITS.items():
        if unit in units:
            return category
    return None


def _validate(category: str, from_unit: str, to_unit: str) -> None:
    '''Ensure both units belong to the given category.

    Raises ValueError for unknown units and for units of another category.
    '''
    allowed = _CATEGORY_UNITS[category]
    for unit in (from_unit, to_unit):
        if unit in allowed:
            continue
        owner = unit_category(unit)
        if owner is not None:
            raise ValueError(
                'cannot convert between categories: {!r} is a {} unit, not a {} unit'.format(
                    unit, owner, category
                )
            )
        raise ValueError('unknown {} unit: {!r}'.format(category, unit))


def _finite(value: float) -> float:
    '''Convert the value to float and reject NaN and infinity.'''
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('value must be a finite number, got {}'.format(value))
    return number


def _convert_linear(
    value: float,
    from_unit: str,
    to_unit: str,
    factors: dict[str, float],
    category: str,
) -> float:
    _validate(category, from_unit, to_unit)
    number = _finite(value)
    if from_unit == to_unit:
        return number
    return number * factors[from_unit] / factors[to_unit]


def convert_length(value: float, from_unit: str, to_unit: str) -> float:
    '''Convert a length between two length units.'''
    return _convert_linear(value, from_unit, to_unit, LENGTH_UNITS, 'length')


def convert_weight(value: float, from_unit: str, to_unit: str) -> float:
    '''Convert a weight between two weight units.'''
    return _convert_linear(value, from_unit, to_unit, WEIGHT_UNITS, 'weight')


def _to_celsius(value: float, unit: str) -> float:
    if unit == 'C':
        return value
    if unit == 'F':
        return (value - 32.0) * 5.0 / 9.0
    return value - 273.15


def _from_celsius(celsius: float, unit: str) -> float:
    if unit == 'C':
        return celsius
    if unit == 'F':
        return celsius * 9.0 / 5.0 + 32.0
    return celsius + 273.15


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    '''Convert a temperature between C, F and K.

    Values below absolute zero are rejected with ValueError.
    '''
    _validate('temperature', from_unit, to_unit)
    number = _finite(value)
    celsius = _to_celsius(number, from_unit)
    if celsius < ABSOLUTE_ZERO_C - _EPSILON:
        raise ValueError(
            'temperature {} {} is below absolute zero'.format(number, from_unit)
        )
    if from_unit == to_unit:
        return number
    return _from_celsius(celsius, to_unit)
