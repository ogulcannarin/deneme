"""FIFO lot primitives for cost-tracked stock. All amounts are integer kurus."""


def _is_plain_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Lot:
    """A batch of units received at one integer unit cost."""

    __slots__ = ('_qty', '_unit_cost')

    def __init__(self, qty: int, unit_cost: int) -> None:
        if not _is_plain_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive integer')
        if not _is_plain_int(unit_cost) or unit_cost < 0:
            raise ValueError('unit_cost must be a non-negative integer')
        self._qty = qty
        self._unit_cost = unit_cost

    @property
    def qty(self) -> int:
        return self._qty

    @property
    def unit_cost(self) -> int:
        return self._unit_cost

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Lot):
            return NotImplemented
        return self._qty == other._qty and self._unit_cost == other._unit_cost

    __hash__ = None  # type: ignore[assignment]

    def __repr__(self) -> str:
        return 'Lot(' + str(self._qty) + ', ' + str(self._unit_cost) + ')'


class LotQueue:
    """Lots kept in arrival order; the oldest lot is consumed first."""

    def __init__(self) -> None:
        self._lots: list[Lot] = []

    def add(self, lot: Lot) -> None:
        if not isinstance(lot, Lot):
            raise TypeError('lot must be a Lot instance')
        self._lots.append(lot)

    def available(self) -> int:
        return sum(lot.qty for lot in self._lots)

    def value(self) -> int:
        return sum(lot.qty * lot.unit_cost for lot in self._lots)

    def lots(self) -> list[tuple[int, int]]:
        return [(lot.qty, lot.unit_cost) for lot in self._lots]

    def take_lots(self, qty: int) -> list[Lot]:
        """Remove qty units oldest-first and return the consumed pieces.

        All validation happens before the queue is modified.
        """
        if not _is_plain_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive integer')
        if qty > self.available():
            raise ValueError('insufficient stock: requested ' + str(qty)
                             + ', available ' + str(self.available()))

        taken: list[Lot] = []
        remaining = qty
        index = 0
        while remaining > 0:
            lot = self._lots[index]
            if lot.qty <= remaining:
                taken.append(lot)
                remaining -= lot.qty
                index += 1
            else:
                taken.append(Lot(remaining, lot.unit_cost))
                break

        rest = self._lots[index:]
        if remaining > 0:
            head = rest[0]
            rest[0] = Lot(head.qty - remaining, head.unit_cost)
        self._lots = rest
        return taken

    def take(self, qty: int) -> int:
        """Remove qty units oldest-first and return their total cost."""
        pieces = self.take_lots(qty)
        return sum(piece.qty * piece.unit_cost for piece in pieces)
