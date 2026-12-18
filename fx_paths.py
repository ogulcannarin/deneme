"""Currency conversion route search and arbitrage detection (standard library only)."""

ARBITRAGE_TOLERANCE: float = 1e-9
_UNREACHED: float = -1.0


def _validate_rates(rates: list[tuple[str, str, float]]) -> None:
    for a, b, r in rates:
        if not r > 0:
            raise ValueError(f"rate {a!r}->{b!r} must be greater than 0, got {r!r}")


def _build_index(rates: list[tuple[str, str, float]]) -> tuple[list[str], dict[str, int]]:
    currencies = sorted({c for a, b, _ in rates for c in (a, b)})
    return currencies, {c: i for i, c in enumerate(currencies)}


def _build_weights(
    rates: list[tuple[str, str, float]], index: dict[str, int], n: int
) -> list[list[float | None]]:
    """Return an n x n matrix holding the highest rate per ordered pair (self-rates skipped)."""
    weights: list[list[float | None]] = [[None] * n for _ in range(n)]
    for a, b, r in rates:
        if a == b:
            continue
        i = index[a]
        j = index[b]
        current = weights[i][j]
        if current is None or r > current:
            weights[i][j] = r
    return weights


def best_rate(
    rates: list[tuple[str, str, float]], source: str, target: str
) -> tuple[float, list[str]]:
    """Return the highest product route from source to target and the route itself."""
    rates = list(rates)
    _validate_rates(rates)
    if source == target:
        return 1.0, [source]

    currencies, index = _build_index(rates)
    if source not in index:
        raise KeyError(source)
    if target not in index:
        raise KeyError(target)

    n = len(currencies)
    weights = _build_weights(rates, index, n)
    s = index[source]
    t = index[target]
    s_bit = 1 << s
    size = 1 << n

    dp: list[list[float]] = [[_UNREACHED] * n for _ in range(size)]
    parent: list[list[int]] = [[-1] * n for _ in range(size)]
    dp[s_bit][s] = 1.0

    for mask in range(size):
        if not (mask & s_bit):
            continue
        row = dp[mask]
        for v in range(n):
            cur = row[v]
            if cur < 0.0:
                continue
            w_row = weights[v]
            for u in range(n):
                w = w_row[u]
                if w is None or ((mask >> u) & 1):
                    continue
                nm = mask | (1 << u)
                cand = cur * w
                if cand > dp[nm][u]:
                    dp[nm][u] = cand
                    parent[nm][u] = v

    best = _UNREACHED
    best_mask = -1
    for mask in range(size):
        if not (mask & s_bit) or not ((mask >> t) & 1):
            continue
        if dp[mask][t] > best:
            best = dp[mask][t]
            best_mask = mask

    if best_mask < 0:
        raise ValueError(f"no route from {source!r} to {target!r}")

    path = [t]
    mask = best_mask
    node = t
    while node != s:
        prev = parent[mask][node]
        mask ^= 1 << node
        node = prev
        path.append(node)
    path.reverse()
    return best, [currencies[i] for i in path]


def _cycle_from(
    start: int, weights: list[list[float | None]], n: int, threshold: float
) -> list[int] | None:
    """Find a simple cycle through start (using only indices >= start) above threshold."""
    m = n - start
    local = [[weights[start + k][start + l] for l in range(m)] for k in range(m)]
    size = 1 << m
    dp: list[list[float]] = [[_UNREACHED] * m for _ in range(size)]
    parent: list[list[int]] = [[-1] * m for _ in range(size)]
    dp[1][0] = 1.0

    for mask in range(1, size, 2):
        row = dp[mask]
        for v in range(m):
            cur = row[v]
            if cur < 0.0:
                continue
            if v != 0:
                back = local[v][0]
                if back is not None and cur * back > threshold:
                    path = [v]
                    cur_mask = mask
                    node = v
                    while node != 0:
                        prev = parent[cur_mask][node]
                        cur_mask ^= 1 << node
                        node = prev
                        path.append(node)
                    path.reverse()
                    return [start + k for k in path] + [start]
            w_row = local[v]
            for u in range(1, m):
                w = w_row[u]
                if w is None or ((mask >> u) & 1):
                    continue
                nm = mask | (1 << u)
                cand = cur * w
                if cand > dp[nm][u]:
                    dp[nm][u] = cand
                    parent[nm][u] = v
    return None


def find_arbitrage(rates: list[tuple[str, str, float]]) -> list[str] | None:
    """Return a simple cycle with product above 1 + 1e-9, or None if there is none."""
    rates = list(rates)
    _validate_rates(rates)
    if not rates:
        return None

    threshold = 1.0 + ARBITRAGE_TOLERANCE
    for a, b, r in rates:
        if a == b and r > threshold:
            return [a, a]

    currencies, index = _build_index(rates)
    n = len(currencies)
    weights = _build_weights(rates, index, n)
    for start in range(n):
        cycle = _cycle_from(start, weights, n, threshold)
        if cycle is not None:
            return [currencies[i] for i in cycle]
    return None
