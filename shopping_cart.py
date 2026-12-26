'''Shopping cart module with Decimal-based money arithmetic.

Design decisions:
- One line per normalized product name; repeated adds sum the quantity.
- A repeated name with a different unit price is rejected with ValueError.
- Percentage discounts are stored in order and compound: each new discount applies
  to the amount left after the previous ones.
- All money values are Decimal. Floats are converted through str() to avoid binary artifacts.
- The final total is quantized to 0.01 with ROUND_HALF_UP, and only once, at the end.
- An optional flat shipping fee applies unless the post-discount total is strictly greater
  than the free-shipping threshold. total() never includes shipping; grand_total() does.
'''

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext
from typing import Any, Optional, Union

CENT: Decimal = Decimal('0.01')
HUNDRED: Decimal = Decimal('100')
ONE: Decimal = Decimal('1')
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


def _validate_money_amount(value: object, field: str) -> Decimal:
    '''Validate a non-negative finite money amount.'''
    amount = _to_decimal(value, field)
    if amount < ZERO:
        raise ValueError(f'{field} must not be negative')
    return amount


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


def _validate_percent(percent: object) -> Decimal:
    '''Validate a discount percentage: a finite Decimal in the range [0, 100].'''
    value = _to_decimal(percent, 'percent')
    if value < ZERO or value > HUNDRED:
        raise ValueError('discount percent must be between 0 and 100')
    return value


class Cart:
    '''Shopping cart holding one line per product name and compounding percentage discounts.'''

    def __init__(
        self,
        shipping_fee: MoneyInput = 0,
        free_shipping_threshold: Optional[MoneyInput] = None,
    ) -> None:
        '''Create an empty cart with no discount.

        shipping_fee is charged unless the post-discount total is strictly greater than
        free_shipping_threshold. A threshold of None means the fee is always charged.

        Raises:
            ValueError: if shipping_fee or free_shipping_threshold is invalid or negative.
        '''
        self._lines: dict[str, CartLine] = {}
        self._discounts: list[Decimal] = []
        self._shipping_fee: Decimal = _validate_money_amount(shipping_fee, 'shipping_fee')
        self._free_shipping_threshold: Optional[Decimal] = None
        if free_shipping_threshold is not None:
            self._free_shipping_threshold = _validate_money_amount(
                free_shipping_threshold, 'free_shipping_threshold'
            )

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

    def set_quantity(self, name: str, quantity: int) -> None:
        '''Set the quantity of an existing line; a quantity of 0 removes the line.

        The line order and unit price are kept. The quantity is validated before the
        product lookup.

        Raises:
            ValueError: if quantity is not a non-negative int (bool is rejected).
            KeyError: if the product is not in the cart.
        '''
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError('quantity must be an int')
        if quantity < 0:
            raise ValueError('quantity must not be negative')
        key = _normalize_name(name)
        if key not in self._lines:
            raise KeyError(key)
        if quantity == 0:
            del self._lines[key]
        else:
            self._lines[key].quantity = quantity

    def merge(self, other: Cart) -> None:
        '''Add every line of another cart into this cart.

        Shared products have their quantities summed; new products are appended in the
        order of the other cart. The other cart, including its discounts, is never changed
        or copied. All unit prices are checked before any change is made, so a price
        mismatch raises ValueError and leaves this cart unchanged. Merging a cart with
        itself doubles every quantity.

        Raises:
            ValueError: if other is not a Cart, or a shared product has a different unit price.
        '''
        if not isinstance(other, Cart):
            raise ValueError('other must be a Cart')
        incoming = other.items()
        for name, _quantity, unit_price in incoming:
            existing = self._lines.get(name)
            if existing is not None and existing.unit_price != unit_price:
                raise ValueError(
                    f'product {name!r} has unit price {existing.unit_price} here '
                    f'but {unit_price} in the other cart'
                )
        for name, quantity, unit_price in incoming:
            existing = self._lines.get(name)
            if existing is None:
                self._lines[name] = CartLine(quantity=quantity, unit_price=unit_price)
            else:
                existing.quantity += quantity

    def apply_discount(self, percent: MoneyInput) -> None:
        '''Add a percentage discount that compounds with the discounts already applied.

        The value is validated before any state changes, so an invalid value leaves
        the existing discounts unchanged.

        Raises:
            ValueError: if percent is not a number in the range [0, 100].
        '''
        value = _validate_percent(percent)
        self._discounts.append(value)

    def clear_discount(self) -> None:
        '''Remove all applied discounts.'''
        self._discounts = []

    def _remaining_factor(self) -> Decimal:
        '''Return the product of (100 - p) / 100 over all stored discounts.'''
        factor = ONE
        with localcontext() as ctx:
            ctx.prec = 200
            for percent in self._discounts:
                factor = factor * (HUNDRED - percent) / HUNDRED
        return factor

    @property
    def discount_percent(self) -> Optional[Decimal]:
        '''Return the effective total discount as a percentage, or None if no discount is set.'''
        if not self._discounts:
            return None
        factor = self._remaining_factor()
        with localcontext() as ctx:
            ctx.prec = 200
            effective = HUNDRED * (ONE - factor)
        return effective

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
        '''Return the cart total after all discounts, rounded to 2 places with ROUND_HALF_UP.

        An empty cart returns Decimal('0'). Shipping is never included.
        '''
        if not self._lines:
            return Decimal('0')
        subtotal = self.subtotal()
        with localcontext() as ctx:
            ctx.prec = 200
            amount = subtotal * self._remaining_factor()
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)

    def shipping_cost(self) -> Decimal:
        '''Return the shipping fee for this cart.

        Returns Decimal('0') when no fee is set or when total() is strictly greater than
        the free-shipping threshold. Otherwise returns the fee, including when total()
        equals the threshold.
        '''
        if self._shipping_fee == ZERO:
            return ZERO
        if self._free_shipping_threshold is not None and self.total() > self._free_shipping_threshold:
            return ZERO
        return self._shipping_fee

    def grand_total(self) -> Decimal:
        '''Return total() plus shipping_cost(), rounded to 2 places with ROUND_HALF_UP.'''
        with localcontext() as ctx:
            ctx.prec = 200
            amount = self.total() + self.shipping_cost()
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)

    def summary(self) -> dict[str, Any]:
        '''Return lines, rounded subtotal, discount amount and total as a dict.

        Each line holds name, quantity, unit_price and the unrounded amount.
        subtotal is the undiscounted sum rounded to 2 places with ROUND_HALF_UP,
        total equals total(), and discount equals subtotal minus total.
        '''
        lines = [
            {
                'name': name,
                'quantity': line.quantity,
                'unit_price': line.unit_price,
                'amount': line.amount,
            }
            for name, line in self._lines.items()
        ]
        with localcontext() as ctx:
            ctx.prec = 200
            subtotal = self.subtotal().quantize(CENT, rounding=ROUND_HALF_UP)
        total = self.total()
        with localcontext() as ctx:
            ctx.prec = 200
            discount = subtotal - total
        return {'lines': lines, 'subtotal': subtotal, 'discount': discount, 'total': total}
