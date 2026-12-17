import re
from typing import Dict, List

_SKU_RE = re.compile('[A-Z]{3}-[0-9]{4}')
_MIN_PRICE = 1
_MAX_PRICE = 5000000
_MIN_WEIGHT = 1
_MAX_WEIGHT = 30000


class Product:
    def __init__(self, sku: str, name: str, unit_price: int, weight_g: int) -> None:
        self.sku = sku
        self.name = name
        self.unit_price = unit_price
        self.weight_g = weight_g
        self.retired = False


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_price(unit_price: object) -> None:
    if not _is_int(unit_price):
        raise ValueError('unit_price must be an integer')
    if not _MIN_PRICE <= unit_price <= _MAX_PRICE:
        raise ValueError('unit_price out of range')


def _check_weight(weight_g: object) -> None:
    if not _is_int(weight_g):
        raise ValueError('weight_g must be an integer')
    if not _MIN_WEIGHT <= weight_g <= _MAX_WEIGHT:
        raise ValueError('weight_g out of range')


class Catalog:
    def __init__(self) -> None:
        self._products: Dict[str, Product] = {}

    def add(self, sku: str, name: str, unit_price: int, weight_g: int) -> None:
        if not isinstance(sku, str) or _SKU_RE.fullmatch(sku) is None:
            raise ValueError('sku must match AAA-0000')
        if sku in self._products:
            raise ValueError('duplicate sku: ' + sku)
        if not isinstance(name, str):
            raise ValueError('name must be a string')
        _check_price(unit_price)
        _check_weight(weight_g)
        self._products[sku] = Product(sku, name, unit_price, weight_g)

    def get(self, sku: str) -> Product:
        return self._products[sku]

    def set_price(self, sku: str, unit_price: int) -> None:
        product = self._products[sku]
        _check_price(unit_price)
        product.unit_price = unit_price

    def retire(self, sku: str) -> None:
        product = self._products[sku]
        product.retired = True

    def search(self, text: str) -> List[Product]:
        needle = text.lower()
        found = [
            product
            for product in self._products.values()
            if not product.retired and needle in product.name.lower()
        ]
        return sorted(found, key=lambda product: (product.name, product.sku))
