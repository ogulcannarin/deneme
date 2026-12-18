from typing import Dict

from fifo_lots import Lot, LotQueue


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class StockLedger:
    '''Per-sku FIFO stock ledger with cogs and loss accounting.'''

    def __init__(self) -> None:
        self._queues: Dict[str, LotQueue] = {}
        self._cogs: Dict[str, int] = {}
        self._loss: Dict[str, int] = {}

    @staticmethod
    def _check_sku(sku: object) -> None:
        if not isinstance(sku, str):
            raise TypeError('sku must be a str')

    def _existing(self, sku: object) -> LotQueue:
        self._check_sku(sku)
        queue = self._queues.get(sku)
        if queue is None:
            raise KeyError(sku)
        return queue

    def receive(self, sku: str, qty: int, unit_cost: int) -> None:
        self._check_sku(sku)
        lot = Lot(qty, unit_cost)
        queue = self._queues.get(sku)
        if queue is None:
            queue = LotQueue()
            self._queues[sku] = queue
        queue.add(lot)

    def ship(self, sku: str, qty: int) -> int:
        queue = self._existing(sku)
        cost = queue.take(qty)
        self._cogs[sku] = self._cogs.get(sku, 0) + cost
        return cost

    def adjust(self, sku: str, delta: int) -> None:
        queue = self._existing(sku)
        if not _is_int(delta):
            raise ValueError('delta must be an int')
        if delta == 0:
            raise ValueError('delta must not be zero')
        if delta < 0:
            cost = queue.take(-delta)
            self._loss[sku] = self._loss.get(sku, 0) + cost
        else:
            unit_cost = queue.tail_unit_cost()
            queue.add(Lot(delta, unit_cost))

    def transfer_to(self, other: 'StockLedger', sku: str, qty: int) -> None:
        if not isinstance(other, StockLedger):
            raise TypeError('other must be a StockLedger')
        queue = self._existing(sku)
        if not _is_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive int')
        if qty > queue.available():
            raise ValueError('insufficient stock')
        taken = queue.take_lots(qty)
        target = other._queues.get(sku)
        if target is None:
            target = LotQueue()
            other._queues[sku] = target
        for lot in taken:
            target.add(lot)

    def report(self) -> Dict[str, Dict[str, int]]:
        result: Dict[str, Dict[str, int]] = {}
        for sku, queue in self._queues.items():
            result[sku] = {
                'on_hand': queue.available(),
                'value': queue.value(),
                'cogs': self._cogs.get(sku, 0),
                'loss': self._loss.get(sku, 0),
            }
        return result
