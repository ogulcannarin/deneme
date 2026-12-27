'''Warehouse shelf slotting: weight/volume-limited placement and expiry-first picking.'''

from typing import Any, Iterable, List, Sequence, Tuple


def _check_number(value: Any, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f'{name} must be a number, got {value!r}')
    if value < 0:
        raise ValueError(f'{name} must not be negative, got {value!r}')


class Product:
    '''A stock item with weight, volume and expiry date.

    shelf_id records the shelf the product was last stored on or picked from
    (None until the product is first placed).
    '''

    def __init__(self, product_id: Any, weight: float, volume: float, expiry_date: Any) -> None:
        _check_number(weight, 'weight')
        _check_number(volume, 'volume')
        self.product_id = product_id
        self.weight = weight
        self.volume = volume
        self.expiry_date = expiry_date
        self.shelf_id: Any = None


class Shelf:
    '''A shelf with weight and volume limits holding a list of products.'''

    def __init__(self, shelf_id: Any, weight_limit: float, volume_limit: float) -> None:
        _check_number(weight_limit, 'weight_limit')
        _check_number(volume_limit, 'volume_limit')
        self.shelf_id = shelf_id
        self.weight_limit = weight_limit
        self.volume_limit = volume_limit
        self.products: List[Product] = []
        self.total_weight: float = 0
        self.total_volume: float = 0

    def fits(self, product: Product) -> bool:
        return (self.total_weight + product.weight <= self.weight_limit
                and self.total_volume + product.volume <= self.volume_limit)

    def recompute_totals(self) -> None:
        self.total_weight = sum(p.weight for p in self.products)
        self.total_volume = sum(p.volume for p in self.products)


def _check_shelves(shelves: Sequence[Any]) -> None:
    for shelf in shelves:
        if not isinstance(shelf, Shelf):
            raise ValueError(f'shelves must contain Shelf objects, got {shelf!r}')


def place(product: Product, shelves: Iterable[Shelf]) -> Shelf:
    '''Place product on the first shelf in list order that fits both limits.'''
    if not isinstance(product, Product):
        raise ValueError(f'product must be a Product, got {product!r}')
    shelf_list = list(shelves)
    _check_shelves(shelf_list)
    for shelf in shelf_list:
        if shelf.fits(product):
            shelf.products.append(product)
            product.shelf_id = shelf.shelf_id
            shelf.recompute_totals()
            return shelf
    raise ValueError(f'no shelf can take product {product.product_id!r}')


def pick_order(shelves: Iterable[Shelf], quantity: int) -> Tuple[List[Product], List[Shelf]]:
    '''Pick the quantity products with the earliest expiry dates.

    Returns (picked_products, affected_shelves). Picked products are removed
    from their shelves. Affected shelves are sorted by shelf_id ascending.
    All validation happens before any shelf is modified.
    '''
    shelf_list = list(shelves)
    _check_shelves(shelf_list)
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise ValueError(f'quantity must be an int, got {quantity!r}')
    if quantity < 0:
        raise ValueError(f'quantity must not be negative, got {quantity!r}')

    candidates: List[Tuple[Product, Shelf]] = [
        (product, shelf) for shelf in shelf_list for product in shelf.products
    ]
    if quantity > len(candidates):
        raise ValueError(
            f'requested {quantity} products but only {len(candidates)} are in stock'
        )

    chosen = sorted(candidates, key=lambda pair: pair[0].expiry_date)[:quantity]

    picked_ids = set()
    affected_ids = set()
    affected: List[Shelf] = []
    picked: List[Product] = []
    for product, shelf in chosen:
        picked_ids.add(id(product))
        product.shelf_id = shelf.shelf_id
        picked.append(product)
        if id(shelf) not in affected_ids:
            affected_ids.add(id(shelf))
            affected.append(shelf)

    for shelf in affected:
        shelf.products[:] = [p for p in shelf.products if id(p) not in picked_ids]
        shelf.recompute_totals()

    affected.sort(key=lambda s: s.shelf_id)
    return picked, affected
