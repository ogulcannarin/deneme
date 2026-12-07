'''Shopping cart module with Decimal-based money arithmetic.

Design decisions:
- One line per normalized product name; repeated adds sum the quantity.
- A repeated name with a different unit price is rejected with ValueError.
- The percentage discount applies to the whole cart subtotal and replaces any previous discount.
- All money values are Decimal. Floats are converted through str() to avoid binary artifacts.
- The final total is quantized to 0.01 with ROUND_HALF_UP, and only once, at the end.
'''

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Optional, Union

CENT: Decimal = Decimal('0.01')
HUNDRED: Decimal = Decimal('100')
ZERO: Decimal = Decimal('0')

MoneyInput = Union[Decimal, int, float, str]


@dataclass
class CartLine:
    '''A single cart line: total quantity and the unit price for that product.'''

    quantity: int
    unit_price: Decimal

    @property
    def amount(self) -> Decimal:
        '''Return quantity multiplied by unit price, without rounding.'''
        return self.unit_price * self.quantity


def _to_decimal(value: object, field: str) -> Decimal:
    '''Convert a numeric input into a finite Decimal.

    Raises ValueError for bool, non-numeric, non-finite, or unparseable values.
    '''
    if isinstance(value, bool):
        raise ValueError(f'{field} must be a number, not bool')
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, (int, float, str)):
        try:
            result = Decimal(str(value).strip())
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f'{field} is not a valid number: {value!r}') from exc
    else:
        raise ValueError(f'{field} must be a Decimal, int, float or numeric str')
    if not result.is_finite():
        raise ValueError(f'{field} must be a finite number')
    return result


def _normalize_name(name: object) -> str:
    '''Validate a product name and return it stripped of surrounding whitespace.'''
    if not isinstance(name, str):
        raise ValueError('product name must be a str')
    normalized = name.strip()
    if not normalized:
        raise ValueError('product name must not be empty')
    return normalized


def _validate_quantity(quantity: object) -> int:
    '''Validate that quantity is an int >= 1 (bool is rejected).'''
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise ValueError('quantity must be an int')
    if quantity < 1:
        raise ValueError('quantity must be at least 1')
    return quantity


def _validate_unit_price(unit_price: object) -> Decimal:
    '''Validate a unit price: a finite Decimal that is >= 0.'''
    price = _to_decimal(unit_price, 'unit_price')
    if price < ZERO:
        raise ValueError('unit_price must not be negative')
    return price


class Cart:
    '''Shopping cart holding one line per product name and an optional percentage discount.'''

    def __init__(self) -> None:
        '''Create an empty cart with no discount.'''
        self._lines: dict[str, CartLine] = {}
        self._discount_percent: Optional[Decimal] = None

    def add_item(self, name: str, quantity: int, unit_price: MoneyInput) -> None:
        '''Add a product to the cart.

        If the product already exists, its quantity is summed into the existing line.
        A different unit price for an existing product raises ValueError.

        Raises:
            ValueError: for an invalid name, quantity, or unit price, or a price mismatch.
        '''
        key = _normalize_name(name)
        qty = _validate_quantity(quantity)
        price = _validate_unit_price(unit_price)
        line = self._lines.get(key)
        if line is None:
            self._lines[key] = CartLine(quantity=qty, unit_price=price)
            return
        if line.unit_price != price:
            raise ValueError(
                f'product {key!r} already in cart with unit price {line.unit_price}; '
                f'got {price}'
            )
        line.quantity += qty

    def remove_item(self, name: str) -> None:
        '''Remove the entire line for a product.

        Raises:
            KeyError: if the product is not in the cart.
        '''
        key = _normalize_name(name)
        if key not in self._lines:
            raise KeyError(key)
        del self._lines[key]

    def apply_discount(self, percent: MoneyInput) -> None:
        '''Set the percentage discount for the whole cart, replacing any previous one.

        Raises:
            ValueError: if percent is not a number in the range [0, 100].
        '''
        value = _to_decimal(percent, 'percent')
        if value < ZERO or value > HUNDRED:
            raise ValueError('discount percent must be between 0 and 100')
        self._discount_percent = value

    def clear_discount(self) -> None:
        '''Remove the current discount, if any.'''
        self._discount_percent = None

    @property
    def discount_percent(self) -> Optional[Decimal]:
        '''Return the current discount percentage, or None if no discount is set.'''
        return self._discount_percent

    @property
    def line_count(self) -> int:
        '''Return the number of distinct product lines in the cart.'''
        return len(self._lines)

    def items(self) -> list[tuple[str, int, Decimal]]:
        '''Return (name, quantity, unit_price) tuples in insertion order.'''
        return [(name, line.quantity, line.unit_price) for name, line in self._lines.items()]

    def subtotal(self) -> Decimal:
        '''Return the sum of all line amounts before discount, without rounding.'''
        result = ZERO
        for line in self._lines.values():
            result += line.amount
        return result

    def total(self) -> Decimal:
        '''Return the cart total after discount, rounded to 2 places with ROUND_HALF_UP.

        An empty cart returns Decimal('0').
        '''
        if not self._lines:
            return Decimal('0')
        amount = self.subtotal()
        if self._discount_percent is not None:
            amount = amount * (HUNDRED - self._discount_percent) / HUNDRED
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)
