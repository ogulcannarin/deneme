from typing import List, Tuple


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Lot:
    '''Immutable stock lot: qty units, each costing unit_cost kuruş.'''

    __slots__ = ('_qty', '_unit_cost')

    def __init__(self, qty: int, unit_cost: int) -> None:
        if not _is_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive int')
        if not _is_int(unit_cost) or unit_cost < 0:
            raise ValueError('unit_cost must be a non-negative int')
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
        return (self._qty, self._unit_cost) == (other._qty, other._unit_cost)

    def __hash__(self) -> int:
        return hash((self._qty, self._unit_cost))

    def __repr__(self) -> str:
        return f'Lot(qty={self._qty}, unit_cost={self._unit_cost})'


class LotQueue:
    '''FIFO queue of lots kept in arrival order (oldest first).'''

    def __init__(self) -> None:
        self._lots: List[Lot] = []

    def add(self, lot: Lot) -> None:
        if not isinstance(lot, Lot):
            raise TypeError('lot must be a Lot')
        self._lots.append(Lot(lot.qty, lot.unit_cost))

    def available(self) -> int:
        return sum(lot.qty for lot in self._lots)

    def value(self) -> int:
        return sum(lot.qty * lot.unit_cost for lot in self._lots)

    def lots(self) -> List[Tuple[int, int]]:
        return [(lot.qty, lot.unit_cost) for lot in self._lots]

    def tail_unit_cost(self) -> int:
        '''Unit cost of the newest lot still on hand.'''
        if not self._lots:
            raise ValueError('queue is empty')
        return self._lots[-1].unit_cost

    def take_lots(self, qty: int) -> List[Lot]:
        if not _is_int(qty):
            raise ValueError('qty must be an int')
        if qty <= 0:
            raise ValueError('qty must be positive')
        if qty > self.available():
            raise ValueError('insufficient stock')
        taken: List[Lot] = []
        remaining = qty
        while remaining > 0:
            head = self._lots[0]
            if head.qty <= remaining:
                taken.append(Lot(head.qty, head.unit_cost))
                remaining -= head.qty
                del self._lots[0]
            else:
                taken.append(Lot(remaining, head.unit_cost))
                self._lots[0] = Lot(head.qty - remaining, head.unit_cost)
                remaining = 0
        return taken

    def take(self, qty: int) -> int:
        return sum(lot.qty * lot.unit_cost for lot in self.take_lots(qty))
