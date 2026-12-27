# Warehouse Shelf Slotting

A small pure-Python in-memory library for placing incoming products on weight- and volume-limited shelves and picking stock in expiry order.

## Model

- `Product(product_id, weight, volume, expiry_date)`
- `Shelf(shelf_id, weight_limit, volume_limit)` with `products`, `total_weight`, `total_volume`

## Functions

- `place(product, shelves)`: puts the product on the first shelf in list order where both the weight limit and the volume limit still hold. Returns that shelf. Raises `ValueError` if no shelf fits.
- `pick_order(shelves, quantity)`: selects the `quantity` products with the earliest expiry dates across all shelves, removes them from their shelves, and returns `(picked_products, affected_shelves)`. Picked products come in earliest-expiry order; affected shelves are sorted by `shelf_id` ascending. Raises `ValueError` for an invalid or too large quantity, leaving all shelves unchanged.

## Notes

- Totals are recomputed from each shelf's product list after every change.
- Only the Python standard library is used.
