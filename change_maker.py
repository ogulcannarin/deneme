"""Change making with bounded coin stock and a cashier till."""

from typing import Dict


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_stock(stock: object) -> Dict[int, int]:
    if not isinstance(stock, dict):
        raise ValueError("stock must be a dict of denomination to count")
    result: Dict[int, int] = {}
    for denom, count in stock.items():
        if not _is_int(denom) or denom <= 0:
            raise ValueError("denomination must be a positive integer")
        if not _is_int(count) or count < 0:
            raise ValueError("count must be a non-negative integer")
        result[denom] = count
    return result


def make_change(amount: int, stock: dict[int, int]) -> dict[int, int] | None:
    """Return a minimal-coin combination summing to amount within stock limits.

    Among minimal-coin combinations, the one using more of the larger
    denominations is preferred. Returns None when amount is unreachable.
    """
    if not _is_int(amount) or amount < 0:
        raise ValueError("amount must be a non-negative integer")
    working = _validate_stock(stock)
    denoms = sorted((d for d, c in working.items() if c > 0), reverse=True)
    counts = [working[d] for d in denoms]
    n = len(denoms)
    unreachable = amount + 1

    # best[i][a]: minimal coins to make a using denoms[i:].
    best = [[unreachable] * (amount + 1) for _ in range(n + 1)]
    choice = [[0] * (amount + 1) for _ in range(n)]
    best[n][0] = 0

    for i in range(n - 1, -1, -1):
        value = denoms[i]
        limit = counts[i]
        nxt = best[i + 1]
        cur = best[i]
        ch = choice[i]
        for a in range(amount + 1):
            max_c = min(limit, a // value)
            best_total = unreachable
            best_c = 0
            for c in range(max_c + 1):
                sub = nxt[a - c * value]
                if sub >= unreachable:
                    continue
                total = c + sub
                # Ascending scan with <= keeps the largest count among ties.
                if total <= best_total:
                    best_total = total
                    best_c = c
            cur[a] = best_total
            ch[a] = best_c

    if best[0][amount] >= unreachable:
        return None

    result: Dict[int, int] = {}
    remaining = amount
    for i in range(n):
        c = choice[i][remaining]
        if c > 0:
            result[denoms[i]] = c
            remaining -= c * denoms[i]
    return result


class Till:
    """A cash till holding its own copy of the coin stock."""

    def __init__(self, stock: dict[int, int]) -> None:
        validated = _validate_stock(stock)
        self._stock: Dict[int, int] = {d: c for d, c in validated.items() if c > 0}

    def pay(self, price: int, given: dict[int, int]) -> dict[int, int]:
        """Accept given coins for price, return change, and update the stock.

        Raises ValueError and leaves the till unchanged on failure.
        """
        if not _is_int(price) or price < 0:
            raise ValueError("price must be a non-negative integer")
        given_copy = _validate_stock(given)
        given_total = sum(d * c for d, c in given_copy.items())
        change_due = given_total - price
        if change_due < 0:
            raise ValueError("given amount is less than price")

        tentative: Dict[int, int] = dict(self._stock)
        for d, c in given_copy.items():
            tentative[d] = tentative.get(d, 0) + c

        change = make_change(change_due, tentative)
        if change is None:
            raise ValueError("change cannot be made from the till")

        for d, c in change.items():
            tentative[d] -= c
        self._stock = {d: c for d, c in tentative.items() if c > 0}
        return change

    def stock(self) -> dict[int, int]:
        """Return a fresh copy of the stock without zero-count denominations."""
        return {d: c for d, c in self._stock.items() if c > 0}
