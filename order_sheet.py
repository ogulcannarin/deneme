from tier_pricing import unit_price


class Order:
    def __init__(self) -> None:
        self._lines: dict[str, list[int]] = {}

    def add_line(self, sku: str, base_cents: int, qty: int) -> None:
        if not sku:
            raise ValueError("sku must not be empty")
        if sku in self._lines:
            self._lines[sku][1] += qty
        else:
            self._lines[sku] = [base_cents, qty]

    def remove_line(self, sku: str) -> None:
        if sku not in self._lines:
            raise KeyError(sku)
        del self._lines[sku]

    def total(self) -> int:
        result = 0
        for base_cents, total_qty in self._lines.values():
            result += unit_price(base_cents, total_qty) * total_qty
        return result
