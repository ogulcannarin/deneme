# Purchase order aggregating quantities per SKU and totalling in integer cents.

from bulk_pricing import unit_price


class Order:
    def __init__(self) -> None:
        # sku -> [first base_cents, accumulated qty]; insertion-ordered.
        self._lines: dict[str, list[int]] = {}

    def add_line(self, sku: str, base_cents: int, qty: int) -> None:
        if not isinstance(sku, str) or sku.strip() == '':
            raise ValueError('sku must be a non-empty string')
        # Validates base_cents and qty with the same rules as unit_price.
        unit_price(base_cents, qty)
        line = self._lines.get(sku)
        if line is None:
            self._lines[sku] = [base_cents, qty]
        else:
            line[1] += qty

    def total(self) -> int:
        result = 0
        for base_cents, qty in self._lines.values():
            result += unit_price(base_cents, qty) * qty
        return result
