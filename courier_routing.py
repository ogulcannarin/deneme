'''Courier route planning library.

Travel time of a leg is the haversine distance in kilometres multiplied by the
traffic density of that leg (keyed by (start stop id, end stop id), default
1.0) and by minutes_per_km. Routes are built with strict priority: the tier with
the highest priority value is visited first. Routes of up to EXACT_TIER_LIMIT
stops are solved exactly with Held-Karp dynamic programming over the whole route,
with the priority constraint enforced, so the total travel time is minimal.
Larger routes are built tier by tier: within a tier, Held-Karp is used for up to
EXACT_TIER_LIMIT stops and nearest neighbour followed by 2-opt improvement
limited to MAX_TWO_OPT_PASSES passes otherwise; that result is valid but is not
guaranteed to be optimal.

A stop is late when its planned arrival is strictly greater than its deadline.
'''

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

EARTH_RADIUS_KM = 6371.0
EXACT_TIER_LIMIT = 10
MAX_TWO_OPT_PASSES = 100

Point = Tuple[float, float]


def _real(value: Any, name: str) -> float:
    '''Coerce a non-boolean, non-NaN number to float.

    Raises ValueError if the value is not an int/float, or is NaN.
    '''
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + ' must be a number, got ' + repr(value))
    result = float(value)
    if math.isnan(result):
        raise ValueError(name + ' must not be NaN')
    return result


def _finite_number(value: Any, name: str) -> float:
    '''Coerce a real number to float and reject infinities.

    Returns the float value; raises ValueError for non-numbers, NaN or infinity.
    '''
    result = _real(value, name)
    if math.isinf(result):
        raise ValueError(name + ' must be finite')
    return result


def _non_negative(value: Any, name: str) -> float:
    '''Coerce a finite number to float and reject negative values.

    Returns the float value; raises ValueError if it is negative or invalid.
    '''
    result = _finite_number(value, name)
    if result < 0.0:
        raise ValueError(name + ' must not be negative')
    return result


def _check_point(latitude: Any, longitude: Any) -> Point:
    '''Validate a latitude/longitude pair and return it as a (lat, lon) tuple.

    Raises ValueError if either value is not finite or is out of range.
    '''
    lat = _finite_number(latitude, 'latitude')
    lon = _finite_number(longitude, 'longitude')
    if not -90.0 <= lat <= 90.0:
        raise ValueError('latitude out of range: ' + repr(lat))
    if not -180.0 <= lon <= 180.0:
        raise ValueError('longitude out of range: ' + repr(lon))
    return (lat, lon)


@dataclass(frozen=True)
class Delivery:
    '''A delivery stop assigned to one courier.'''

    id: Any
    latitude: float
    longitude: float
    priority: float
    deadline: float
    courier: Any

    def __post_init__(self) -> None:
        '''Validate coordinates, priority and deadline of the stop.'''
        _check_point(self.latitude, self.longitude)
        _finite_number(self.priority, 'priority')
        _real(self.deadline, 'deadline')


@dataclass(frozen=True)
class Courier:
    '''A courier with its depot location.'''

    id: Any
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        '''Validate the depot coordinates of the courier.'''
        _check_point(self.latitude, self.longitude)


def haversine_km(origin: Point, destination: Point) -> float:
    '''Great-circle distance in kilometres between two (lat, lon) points.'''
    lat1, lon1 = origin
    lat2, lon2 = destination
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = phi2 - phi1
    dlmb = math.radians(lon2 - lon1)
    h = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2.0) ** 2
    h = min(1.0, max(0.0, h))
    return 2.0 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def _leg_minutes(origin: Point, destination: Point, density: float, minutes_per_km: float) -> float:
    '''Travel minutes for one leg: distance times traffic density times minutes per km.'''
    return haversine_km(origin, destination) * density * minutes_per_km


def travel_minutes(origin: Any, destination: Any, density: float = 1.0, minutes_per_km: float = 1.0) -> float:
    '''Travel time in minutes for one leg, with traffic density and minutes per km applied.'''
    start = _point_from(origin)
    end = _point_from(destination)
    dens = _non_negative(density, 'density')
    mpk = _non_negative(minutes_per_km, 'minutes_per_km')
    return _leg_minutes(start, end, dens, mpk)


def _point_from(value: Any) -> Point:
    '''Convert a Courier, Delivery, or (lat, lon) pair into a validated Point.'''
    if isinstance(value, (Courier, Delivery)):
        return _check_point(value.latitude, value.longitude)
    if isinstance(value, (tuple, list)) and len(value) == 2:
        return _check_point(value[0], value[1])
    raise ValueError('unsupported point value: ' + repr(value))


def _origin_for(depot: Any, courier_id: Any, own: Mapping[Any, Point]) -> Point:
    '''Return the depot point for one courier.

    The depot may be None (use the courier's own point), a single point applied
    to all couriers, or a mapping keyed by courier id.
    '''
    if depot is None:
        if courier_id in own:
            return own[courier_id]
        raise ValueError('depot is required for courier ' + repr(courier_id))
    if isinstance(depot, Mapping) and 'latitude' not in depot:
        if courier_id not in depot:
            raise ValueError('no depot given for courier ' + repr(courier_id))
        return _point_from(depot[courier_id])
    return _point_from(depot)


def _normalize_traffic(traffic: Any) -> Optional[Dict[Any, float]]:
    '''Validate the traffic mapping and return it keyed by (from_id, to_id) tuples.

    Returns None when no traffic mapping is given.
    '''
    if traffic is None:
        return None
    if not isinstance(traffic, Mapping):
        raise ValueError('traffic must be a mapping keyed by (from_id, to_id)')
    result: Dict[Any, float] = {}
    for key, value in traffic.items():
        if not isinstance(key, tuple) or len(key) != 2:
            raise ValueError('traffic key must be a (from_id, to_id) tuple, got ' + repr(key))
        result[(key[0], key[1])] = _non_negative(value, 'traffic density')
    return result


def _density(traffic: Optional[Dict[Any, float]], from_id: Any, to_id: Any) -> float:
    '''Traffic density of the leg from_id -> to_id, defaulting to 1.0 when missing.'''
    if traffic is None or from_id is None:
        return 1.0
    return traffic.get((from_id, to_id), 1.0)


def _index_stops(stops: Any) -> Dict[Any, Delivery]:
    '''Validate the stops iterable and index it by stop id.

    Raises ValueError for non-Delivery items or duplicate ids.
    '''
    if isinstance(stops, Mapping):
        items: Any = list(stops.values())
    elif isinstance(stops, (str, bytes)):
        raise ValueError('stops must be an iterable of Delivery objects')
    else:
        try:
            items = list(stops)
        except TypeError:
            raise ValueError('stops must be an iterable of Delivery objects')
    index: Dict[Any, Delivery] = {}
    for stop in items:
        if not isinstance(stop, Delivery):
            raise ValueError('every stop must be a Delivery, got ' + repr(stop))
        if stop.id in index:
            raise ValueError('duplicate stop id ' + repr(stop.id))
        index[stop.id] = stop
    return index


def _courier_ids(couriers: Any) -> Tuple[List[Any], Dict[Any, Point]]:
    '''Return the ordered courier ids and the depot points of Courier objects.

    Accepts ids, Courier objects, or a mapping keyed by courier id.
    Raises ValueError on duplicate ids or an invalid container.
    '''
    if isinstance(couriers, Mapping):
        entries: List[Any] = list(couriers.keys())
    elif isinstance(couriers, (str, bytes)):
        raise ValueError('couriers must be an iterable of ids or Courier objects')
    else:
        try:
            entries = list(couriers)
        except TypeError:
            raise ValueError('couriers must be an iterable of ids or Courier objects')
    ids: List[Any] = []
    own: Dict[Any, Point] = {}
    seen: Dict[Any, bool] = {}
    for entry in entries:
        if isinstance(entry, Courier):
            cid = entry.id
            own[cid] = _check_point(entry.latitude, entry.longitude)
        else:
            cid = entry
        if cid in seen:
            raise ValueError('duplicate courier id ' + repr(cid))
        seen[cid] = True
        ids.append(cid)
    return ids, own


@dataclass
class _Context:
    '''Shared state for arrival, lateness and travel-time calculations.'''

    stops: Dict[Any, Delivery]
    traffic: Optional[Dict[Any, float]]
    minutes_per_km: float
    start_time: float

    def arrivals(self, route: Sequence[Any], origin: Point) -> List[Tuple[Any, float]]:
        '''Planned arrival clock (start_time plus travel) for each stop in route order.'''
        result: List[Tuple[Any, float]] = []
        clock = self.start_time
        prev_point = origin
        prev_id: Any = None
        for stop_id in route:
            stop = self.stops.get(stop_id)
            if stop is None:
                raise ValueError('unknown stop id ' + repr(stop_id))
            point = (stop.latitude, stop.longitude)
            density = _density(self.traffic, prev_id, stop_id)
            clock = clock + _leg_minutes(prev_point, point, density, self.minutes_per_km)
            result.append((stop_id, clock))
            prev_point = point
            prev_id = stop_id
        return result

    def late_in(self, arrivals: List[Tuple[Any, float]]) -> List[Any]:
        '''Ids of the stops whose arrival is strictly after their deadline.'''
        return [stop_id for stop_id, when in arrivals if when > self.stops[stop_id].deadline]

    def minutes(self, arrivals: List[Tuple[Any, float]]) -> float:
        '''Total travel minutes from start_time to the last arrival (0.0 when empty).'''
        if not arrivals:
            return 0.0
        return arrivals[-1][1] - self.start_time


def _make_context(stops: Any, traffic: Any, minutes_per_km: Any, start_time: Any) -> _Context:
    '''Validate all inputs and build the shared calculation context.'''
    return _Context(
        stops=_index_stops(stops),
        traffic=_normalize_traffic(traffic),
        minutes_per_km=_non_negative(minutes_per_km, 'minutes_per_km'),
        start_time=_finite_number(start_time, 'start_time'),
    )


def _held_karp(first: List[float], cost: List[List[float]]) -> List[int]:
    '''Exact minimum-cost ordering of all nodes (Held-Karp), returned as node indices.

    first[i] is the cost from the origin to node i; cost[i][j] is the leg cost.
    '''
    n = len(first)
    size = 1 << n
    inf = float('inf')
    best = [[inf] * n for _ in range(size)]
    parent = [[-1] * n for _ in range(size)]
    for i in range(n):
        best[1 << i][i] = first[i]
    for mask in range(1, size):
        for j in range(n):
            if not (mask >> j) & 1:
                continue
            current = best[mask][j]
            if current == inf:
                continue
            for k in range(n):
                if (mask >> k) & 1:
                    continue
                next_mask = mask | (1 << k)
                value = current + cost[j][k]
                if value < best[next_mask][k]:
                    best[next_mask][k] = value
                    parent[next_mask][k] = j
    full = size - 1
    node = min(range(n), key=lambda j: (best[full][j], j))
    order: List[int] = []
    mask = full
    while node != -1:
        order.append(node)
        previous = parent[mask][node]
        mask ^= 1 << node
        node = previous
    order.reverse()
    return order


def _held_karp_tiered(first: List[float], cost: List[List[float]], rank: List[int]) -> List[int]:
    '''Exact minimum-cost ordering that respects strict priority tiers.

    rank[i] is the tier rank of node i (0 is the highest priority). A node may be
    visited next only when its rank equals the lowest rank among the nodes not yet
    visited, so every stop of a higher tier precedes every stop of a lower tier.
    '''
    n = len(first)
    size = 1 << n
    inf = float('inf')
    best = [[inf] * n for _ in range(size)]
    parent = [[-1] * n for _ in range(size)]
    top = min(rank)
    for i in range(n):
        if rank[i] == top:
            best[1 << i][i] = first[i]
    for mask in range(1, size):
        remaining = [rank[i] for i in range(n) if not (mask >> i) & 1]
        if not remaining:
            continue
        allowed = min(remaining)
        for j in range(n):
            if not (mask >> j) & 1:
                continue
            current = best[mask][j]
            if current == inf:
                continue
            for k in range(n):
                if (mask >> k) & 1 or rank[k] != allowed:
                    continue
                next_mask = mask | (1 << k)
                value = current + cost[j][k]
                if value < best[next_mask][k]:
                    best[next_mask][k] = value
                    parent[next_mask][k] = j
    full = size - 1
    node = min(range(n), key=lambda j: (best[full][j], j))
    order: List[int] = []
    mask = full
    while node != -1:
        order.append(node)
        previous = parent[mask][node]
        mask ^= 1 << node
        node = previous
    order.reverse()
    return order


def _two_opt_order(first: List[float], cost: List[List[float]]) -> List[int]:
    '''Heuristic ordering: nearest neighbour start, then bounded 2-opt improvement.

    Runs at most MAX_TWO_OPT_PASSES passes. The result is valid but not guaranteed optimal.
    '''
    n = len(first)
    start = min(range(n), key=lambda i: (first[i], i))
    order: List[int] = [start]
    left = [i for i in range(n) if i != start]
    while left:
        last = order[-1]
        nxt = min(left, key=lambda k: (cost[last][k], k))
        order.append(nxt)
        left = [k for k in left if k != nxt]

    def path_cost(seq: List[int]) -> float:
        '''Total cost of visiting seq in order, starting from the origin.'''
        total = first[seq[0]]
        for a, b in zip(seq, seq[1:]):
            total += cost[a][b]
        return total

    best = path_cost(order)
    for _ in range(MAX_TWO_OPT_PASSES):
        improved = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                candidate = order[:i] + order[i:j + 1][::-1] + order[j + 1:]
                value = path_cost(candidate)
                if value < best - 1e-12:
                    order = candidate
                    best = value
                    improved = True
        if not improved:
            break
    return order


def _cost_matrix(points: List[Point], ids: List[Any], traffic: Optional[Dict[Any, float]],
                 minutes_per_km: float) -> List[List[float]]:
    '''Leg cost matrix between stops, using each leg's start and end stop ids for density.'''
    n = len(points)
    cost = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                density = _density(traffic, ids[i], ids[j])
                cost[i][j] = _leg_minutes(points[i], points[j], density, minutes_per_km)
    return cost


def _best_order(tier: List[Delivery], prev_id: Any, prev_point: Point,
                traffic: Optional[Dict[Any, float]], minutes_per_km: float) -> List[Delivery]:
    '''Order one priority tier to minimise total travel time from the previous position.

    Uses exact search for tiers up to EXACT_TIER_LIMIT stops, otherwise the heuristic.
    '''
    n = len(tier)
    if n <= 1:
        return list(tier)
    points = [(d.latitude, d.longitude) for d in tier]
    first = [_leg_minutes(prev_point, points[i], _density(traffic, prev_id, tier[i].id), minutes_per_km)
             for i in range(n)]
    cost = _cost_matrix(points, [d.id for d in tier], traffic, minutes_per_km)
    if n <= EXACT_TIER_LIMIT:
        order = _held_karp(first, cost)
    else:
        order = _two_opt_order(first, cost)
    return [tier[i] for i in order]


def _best_tiered_route(stops: List[Delivery], origin: Point, traffic: Optional[Dict[Any, float]],
                       minutes_per_km: float) -> List[Any]:
    '''Exact minimum-travel-time route over all stops, with strict priority tiers.

    Used for routes of at most EXACT_TIER_LIMIT stops.
    '''
    points = [(d.latitude, d.longitude) for d in stops]
    ids = [d.id for d in stops]
    first = [_leg_minutes(origin, points[i], _density(traffic, None, ids[i]), minutes_per_km)
             for i in range(len(stops))]
    cost = _cost_matrix(points, ids, traffic, minutes_per_km)
    distinct = sorted(set(d.priority for d in stops), reverse=True)
    rank_of: Dict[float, int] = {}
    for position, value in enumerate(distinct):
        rank_of[value] = position
    rank = [rank_of[d.priority] for d in stops]
    order = _held_karp_tiered(first, cost, rank)
    return [ids[i] for i in order]


def _build_route(stops: List[Delivery], origin: Point, traffic: Optional[Dict[Any, float]],
                 minutes_per_km: float) -> List[Any]:
    '''Build one courier's ordered list of stop ids, higher priority tiers first.'''
    if not stops:
        return []
    if len(stops) <= EXACT_TIER_LIMIT:
        return _best_tiered_route(stops, origin, traffic, minutes_per_km)
    tiers: Dict[float, List[Delivery]] = {}
    for stop in stops:
        tiers.setdefault(stop.priority, []).append(stop)
    route: List[Any] = []
    prev_id: Any = None
    prev_point = origin
    for priority in sorted(tiers, reverse=True):
        ordered = _best_order(tiers[priority], prev_id, prev_point, traffic, minutes_per_km)
        for stop in ordered:
            route.append(stop.id)
        last = ordered[-1]
        prev_id = last.id
        prev_point = (last.latitude, last.longitude)
    return route


def _iter_routes(routes: Any) -> List[Tuple[Any, List[Any]]]:
    '''Normalise a routes mapping into (courier id, list of stop ids) pairs.

    Raises ValueError if routes is not a mapping or a route is not a list of ids.
    '''
    if not isinstance(routes, Mapping):
        raise ValueError('routes must be a mapping of courier id to a list of stop ids')
    result: List[Tuple[Any, List[Any]]] = []
    for cid, route in routes.items():
        if isinstance(route, (str, bytes)):
            raise ValueError('route of courier ' + repr(cid) + ' must be a list of stop ids')
        try:
            ids = list(route)
        except TypeError:
            raise ValueError('route of courier ' + repr(cid) + ' must be a list of stop ids')
        result.append((cid, ids))
    return result


def plan_routes(couriers: Any, stops: Any, depot: Any, traffic: Any = None,
                minutes_per_km: float = 1.0) -> Dict[Any, List[Any]]:
    '''Assign each stop to its courier and order every courier route by priority tier and travel time.'''
    mpk = _non_negative(minutes_per_km, 'minutes_per_km')
    traffic_map = _normalize_traffic(traffic)
    courier_ids, own = _courier_ids(couriers)
    known = set(courier_ids)
    stop_index = _index_stops(stops)
    for stop in stop_index.values():
        if stop.courier not in known:
            raise ValueError('stop ' + repr(stop.id) + ' refers to unknown courier ' + repr(stop.courier))
    routes: Dict[Any, List[Any]] = {}
    for cid in courier_ids:
        origin = _origin_for(depot, cid, own)
        own_stops = [stop for stop in stop_index.values() if stop.courier == cid]
        routes[cid] = _build_route(own_stops, origin, traffic_map, mpk)
    return routes


def find_late(routes: Any, stops: Any, depot: Any, traffic: Any = None,
              minutes_per_km: float = 1.0, start_time: float = 0.0) -> List[Any]:
    '''Return ids of stops whose planned arrival is strictly after their deadline.'''
    ctx = _make_context(stops, traffic, minutes_per_km, start_time)
    late: List[Any] = []
    for cid, route in _iter_routes(routes):
        origin = _origin_for(depot, cid, {})
        late.extend(ctx.late_in(ctx.arrivals(route, origin)))
    return late


def _move_within(ctx: _Context, route: List[Any], origin: Point, stop_id: Any) -> bool:
    '''Move a late stop earlier within its own route if that makes it on time without adding lates.

    Mutates route in place and returns True on success; returns False otherwise.
    '''
    deadline = ctx.stops[stop_id].deadline
    index = route.index(stop_id)
    before = len(ctx.late_in(ctx.arrivals(route, origin)))
    base = route[:index] + route[index + 1:]
    best: Optional[List[Any]] = None
    best_key: Optional[Tuple[int, int]] = None
    for pos in range(index):
        candidate = base[:pos] + [stop_id] + base[pos:]
        arrivals = ctx.arrivals(candidate, origin)
        if dict(arrivals)[stop_id] > deadline:
            continue
        lates = len(ctx.late_in(arrivals))
        if lates >= before:
            continue
        key = (lates, -pos)
        if best_key is None or key < best_key:
            best_key = key
            best = candidate
    if best is None:
        return False
    route[:] = best
    return True


def _move_to_other(ctx: _Context, current: Dict[Any, List[Any]], src: Any, stop_id: Any,
                   origins: Dict[Any, Point]) -> bool:
    '''Move a late stop from src into another courier's route where it arrives on time.

    Chooses the insertion with the fewest late stops, then the least total travel time.
    Only mutates current when a feasible insertion exists; returns True on success.
    '''
    deadline = ctx.stops[stop_id].deadline
    best: Optional[List[Any]] = None
    best_key: Optional[Tuple[int, float]] = None
    best_target: Any = None
    for cid, base in current.items():
        if cid == src:
            continue
        origin = origins[cid]
        before = len(ctx.late_in(ctx.arrivals(base, origin)))
        for pos in range(len(base) + 1):
            candidate = base[:pos] + [stop_id] + base[pos:]
            arrivals = ctx.arrivals(candidate, origin)
            if dict(arrivals)[stop_id] > deadline:
                continue
            lates = len(ctx.late_in(arrivals))
            if lates > before:
                continue
            key = (lates, ctx.minutes(arrivals))
            if best_key is None or key < best_key:
                best_key = key
                best = candidate
                best_target = cid
    if best is None:
        return False
    current[best_target] = best
    current[src] = [sid for sid in current[src] if sid != stop_id]
    return True


def _count_stops(current: Dict[Any, List[Any]]) -> Dict[Any, int]:
    '''Count how many routes contain each stop id.'''
    counts: Dict[Any, int] = {}
    for ids in current.values():
        for sid in ids:
            counts[sid] = counts.get(sid, 0) + 1
    return counts


def _find_courier(current: Dict[Any, List[Any]], stop_id: Any) -> Any:
    '''Return the courier id whose route contains stop_id; raise ValueError if none.'''
    for cid, ids in current.items():
        if stop_id in ids:
            return cid
    raise ValueError('late stop ' + repr(stop_id) + ' is not in any route')


def _as_id_list(late: Any) -> List[Any]:
    '''Normalise the late argument into a list of stop ids (None means empty).'''
    if late is None:
        return []
    if isinstance(late, (str, bytes)):
        return [late]
    try:
        return list(late)
    except TypeError:
        raise ValueError('late must be an iterable of stop ids')


def replan(routes: Any, late: Any, stops: Any, depot: Any, traffic: Any = None,
           minutes_per_km: float = 1.0, start_time: float = 0.0) -> Dict[Any, List[Any]]:
    '''Move late stops to another courier who can reach them on time, else earlier in their own route.

    Transfers to another courier are preferred over reordering within the own route,
    so the remaining stops of the original route keep their order. Stops that cannot
    be made on time stay where they are. Every stop remains in exactly one route.
    '''
    ctx = _make_context(stops, traffic, minutes_per_km, start_time)
    current: Dict[Any, List[Any]] = {}
    for cid, ids in _iter_routes(routes):
        if cid in current:
            raise ValueError('duplicate courier id ' + repr(cid))
        current[cid] = ids
    before_counts = _count_stops(current)
    for sid, count in before_counts.items():
        if count > 1:
            raise ValueError('stop ' + repr(sid) + ' appears more than once in routes')
    origins: Dict[Any, Point] = {cid: _origin_for(depot, cid, {}) for cid in current}
    for sid in dict.fromkeys(_as_id_list(late)):
        src = _find_courier(current, sid)
        if sid not in ctx.late_in(ctx.arrivals(current[src], origins[src])):
            continue
        if _move_to_other(ctx, current, src, sid, origins):
            continue
        _move_within(ctx, current[src], origins[src], sid)
    if _count_stops(current) != before_counts:
        raise RuntimeError('replanning changed the set of stops')
    return current
