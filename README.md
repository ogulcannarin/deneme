\#Githup
ilk branch denemesi
Pull Request öğreniyorum.
İkinci Pull Request çalışmam.
ucuncu pull request çalışmam
deneme 4

## Projenin Amacı

tests
## 


# Shopping Cart Module

`shopping_cart.py` provides a `Cart` class for a simple shopping cart.

## Usage

```python
from shopping_cart import Cart

cart = Cart()
cart.add_item('elma', 2, '1.50')
cart.add_item('elma', 3, '1.50')   # quantities are summed: 5 x 1.50
cart.add_item('ekmek', 1, '2.25')
cart.apply_discount(10)            # discount applies to the whole total
print(cart.total())                # Decimal('9.68')
cart.remove_item('ekmek')
```

## Behaviour

- `add_item(name, quantity, unit_price)`: quantity must be an int of at least 1. Unit price may be a Decimal, int, float, or numeric string, and must be >= 0. Booleans are rejected. Repeated adds of the same name sum quantities. A repeated name with a different unit price raises `ValueError`.
- `remove_item(name)`: removes the whole line. Raises `KeyError` if the product is not in the cart.
- `apply_discount(percent)`: percent must be in [0, 100]. A new discount replaces the previous one. Use `clear_discount()` to remove it.
- `total()`: sum of quantity times unit price, minus the discount applied to the whole subtotal, rounded to 0.01 with ROUND_HALF_UP. An empty cart returns `Decimal('0')`.
- Money is handled with `decimal.Decimal` throughout. Floats are converted through `str()`.
