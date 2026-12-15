"""Purchase order aggregating SKU lines with bulk pricing."""

from bulk_pricing import unit_price


class Order:
    """An order holding SKU lines, each with a first base price and accumulated quantity."""

    def __init__(self) -> None:
        self._lines: dict[str, list[int]] = {}

    def add_line(self, sku: str, base_cents: int, qty: int) -> None:
        if sku == "":
            raise ValueError("sku must not be empty")

        line = self._lines.get(sku)
        if line is None:
            self._lines[sku] = [base_cents, qty]
        else:
            line[1] += qty

    def total(self) -> int:
        result = 0
        for base_cents, total_qty in self._lines.values():
            result += unit_price(base_cents, total_qty) * total_qty
        return result
