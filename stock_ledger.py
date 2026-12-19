"""Per-SKU FIFO stock ledger with integer kurus cost tracking."""

from stock_lots import Lot, LotQueue, _is_plain_int


class StockLedger:
    """Tracks FIFO lots, COGS and inventory loss for each SKU."""

    def __init__(self) -> None:
        self._queues: dict[str, LotQueue] = {}
        self._cogs: dict[str, int] = {}
        self._loss: dict[str, int] = {}

    def _queue_for(self, sku: str) -> LotQueue:
        if sku not in self._queues:
            raise KeyError(sku)
        return self._queues[sku]

    def receive(self, sku: str, qty: int, unit_cost: int) -> None:
        lot = Lot(qty, unit_cost)
        if sku not in self._queues:
            self._queues[sku] = LotQueue()
        self._queues[sku].add(lot)

    def ship(self, sku: str, qty: int) -> int:
        queue = self._queue_for(sku)
        cost = queue.take(qty)
        self._cogs[sku] = self._cogs.get(sku, 0) + cost
        return cost

    def adjust(self, sku: str, delta: int) -> None:
        queue = self._queue_for(sku)
        if not _is_plain_int(delta):
            raise ValueError('delta must be an integer')
        if delta == 0:
            raise ValueError('delta must not be zero')
        if delta < 0:
            cost = queue.take(-delta)
            self._loss[sku] = self._loss.get(sku, 0) + cost
            return
        on_hand = queue.lots()
        if not on_hand:
            raise ValueError('no lot on hand to price positive adjustment')
        newest_unit_cost = on_hand[-1][1]
        queue.add(Lot(delta, newest_unit_cost))

    def transfer_to(self, other: 'StockLedger', sku: str, qty: int) -> None:
        if not isinstance(other, StockLedger):
            raise TypeError('other must be a StockLedger')
        queue = self._queue_for(sku)
        pieces = queue.take_lots(qty)
        if sku not in other._queues:
            other._queues[sku] = LotQueue()
        destination = other._queues[sku]
        for piece in pieces:
            destination.add(piece)

    def report(self) -> dict[str, dict[str, int]]:
        result: dict[str, dict[str, int]] = {}
        for sku, queue in self._queues.items():
            result[sku] = {
                'on_hand': queue.available(),
                'value': queue.value(),
                'cogs': self._cogs.get(sku, 0),
                'loss': self._loss.get(sku, 0),
            }
        return result
