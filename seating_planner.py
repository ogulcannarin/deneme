'''Wedding seating planner: assigns attending guests to tables.

All functions are pure: inputs are never modified and results are deterministic.
'''

from collections.abc import Iterable, Mapping
from typing import Any, Optional

_PAIR_TYPES = (tuple, list)


def _as_name(value: Any, what: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f'{what} must be a non-empty string, got {value!r}')
    return value


def _is_collection(value: Any) -> bool:
    return isinstance(value, Iterable) and not isinstance(value, (str, bytes, Mapping))


def _names(values: Any, what: str) -> list[str]:
    if values is None:
        return []
    if not _is_collection(values):
        raise ValueError(f'{what} entries must be a collection of names, got {values!r}')
    return [_as_name(value, what) for value in values]


def _check_known(names: Iterable[str], guest_set: set[str], what: str) -> None:
    for name in names:
        if name not in guest_set:
            raise ValueError(f'{what} is not in the guest list: {name}')


def _parse_capacities(capacities: Any) -> list[tuple[str, int]]:
    if isinstance(capacities, Mapping):
        items = list(capacities.items())
    elif _is_collection(capacities):
        items = []
        for pair in capacities:
            if not isinstance(pair, _PAIR_TYPES) or len(pair) != 2:
                raise ValueError('capacities must map table names to capacities or be (name, capacity) pairs')
            items.append((pair[0], pair[1]))
    else:
        raise ValueError('capacities must be a mapping of table name to capacity')
    tables: list[tuple[str, int]] = []
    seen: set[str] = set()
    for raw_name, capacity in items:
        name = _as_name(raw_name, 'table name')
        if name in seen:
            raise ValueError(f'duplicate table name: {name}')
        seen.add(name)
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
            raise ValueError(f'capacity of table {name} must be a non-negative integer, got {capacity!r}')
        tables.append((name, capacity))
    return tables


def _parse_declined(declined: Any, guest_set: set[str]) -> list[str]:
    if declined is None:
        return []
    if isinstance(declined, Mapping):
        names = [_as_name(key, 'declined guest') for key, flag in declined.items() if flag]
    else:
        names = _names(declined, 'declined guest')
    _check_known(names, guest_set, 'declined guest')
    return names


def _parse_families(families: Any, guest_set: set[str]) -> list[list[str]]:
    if families is None:
        return []
    groups: list[list[str]]
    if isinstance(families, Mapping):
        values = list(families.values())
        if values and all(isinstance(value, str) for value in values):
            by_family: dict[str, list[str]] = {}
            for guest, family_id in families.items():
                key = _as_name(family_id, 'family id')
                by_family.setdefault(key, []).append(_as_name(guest, 'family member'))
            groups = list(by_family.values())
        else:
            groups = [_names(members, 'family member') for members in values]
    elif _is_collection(families):
        groups = [_names(members, 'family member') for members in families]
    else:
        raise ValueError('families must be a mapping or a sequence of groups of guest names')
    result: list[list[str]] = []
    seen: set[str] = set()
    for group in groups:
        members = list(group)
        if not members:
            continue
        _check_known(members, guest_set, 'family member')
        for name in members:
            if name in seen:
                raise ValueError(f'guest {name} belongs to more than one family')
            seen.add(name)
        result.append(members)
    return result


def _parse_avoid(avoid: Any, guest_set: set[str]) -> list[tuple[str, str]]:
    if avoid is None:
        return []
    pairs: list[tuple[str, str]] = []
    if isinstance(avoid, Mapping):
        for guest, others in avoid.items():
            other_names = [others] if isinstance(others, str) else _names(others, 'avoid guest')
            for other in other_names:
                pairs.append((_as_name(guest, 'avoid guest'), _as_name(other, 'avoid guest')))
    elif _is_collection(avoid):
        for entry in avoid:
            if not isinstance(entry, _PAIR_TYPES) or len(entry) != 2:
                raise ValueError('each avoid entry must be a pair of guest names')
            pairs.append((_as_name(entry[0], 'avoid guest'), _as_name(entry[1], 'avoid guest')))
    else:
        raise ValueError('avoid must be a collection of guest pairs or a mapping of guest to guests')
    for first, second in pairs:
        if first == second:
            raise ValueError(f'guest {first} cannot be kept apart from themselves')
    _check_known([name for pair in pairs for name in pair], guest_set, 'avoid guest')
    return pairs


def _has_internal_conflict(members: list[str], conflict_pairs: set[frozenset]) -> bool:
    return any(
        frozenset((first, second)) in conflict_pairs
        for index, first in enumerate(members)
        for second in members[index + 1:]
    )


def _build_units(
    attending: list[str],
    families: list[list[str]],
    pairs: list[tuple[str, str]],
) -> tuple[list[tuple[str, ...]], list[set[int]]]:
    attending_set = set(attending)
    conflict_pairs: set[frozenset] = {
        frozenset(pair) for pair in pairs if pair[0] in attending_set and pair[1] in attending_set
    }
    blocks: list[tuple[str, ...]] = []
    placed: set[str] = set()
    for family in families:
        members = [name for name in family if name in attending_set]
        if not members:
            continue
        if _has_internal_conflict(members, conflict_pairs):
            # Keep-apart wins: members of this family are seated as single units.
            continue
        blocks.append(tuple(sorted(members)))
        placed.update(members)
    units = blocks + [(name,) for name in attending if name not in placed]
    units.sort(key=lambda unit: (-len(unit), unit))
    owner: dict[str, int] = {}
    for index, unit in enumerate(units):
        for name in unit:
            owner[name] = index
    conflicts: list[set[int]] = [set() for _ in units]
    for pair in conflict_pairs:
        first, second = sorted(pair)
        a = owner[first]
        b = owner[second]
        conflicts[a].add(b)
        conflicts[b].add(a)
    return units, conflicts


def _is_distinct_slot(slot: int, occupants: list[set[int]], caps: list[int]) -> bool:
    # Empty tables with equal capacity are interchangeable; only the first is tried.
    if occupants[slot]:
        return True
    return not any(
        not occupants[other] and caps[other] == caps[slot] for other in range(slot)
    )


def _solve(sizes: list[int], conflicts: list[set[int]], caps: list[int]) -> Optional[list[int]]:
    '''Backtracking assignment of units to table slots; returns slot index per unit.'''
    count = len(sizes)
    slots = len(caps)
    suffix = [0] * (count + 1)
    for position in range(count - 1, -1, -1):
        suffix[position] = suffix[position + 1] + sizes[position]
    remaining = list(caps)
    occupants: list[set[int]] = [set() for _ in caps]
    placement = [-1] * count
    next_slot = [0] * count
    free = sum(caps)
    index = 0
    while True:
        if index == count:
            return placement
        if index < 0:
            return None
        size = sizes[index]
        slot = next_slot[index]
        chosen = -1
        while slot < slots:
            if (
                remaining[slot] >= size
                and free - size >= suffix[index + 1]
                and not (conflicts[index] & occupants[slot])
                and _is_distinct_slot(slot, occupants, caps)
            ):
                chosen = slot
                break
            slot += 1
        if chosen >= 0:
            remaining[chosen] -= size
            free -= size
            occupants[chosen].add(index)
            placement[index] = chosen
            next_slot[index] = chosen + 1
            index += 1
            if index < count:
                next_slot[index] = 0
        else:
            next_slot[index] = 0
            index -= 1
            if index >= 0:
                previous = placement[index]
                remaining[previous] += sizes[index]
                free += sizes[index]
                occupants[previous].discard(index)
                placement[index] = -1


def _failure_reason(units: list[tuple[str, ...]], caps: list[int]) -> str:
    largest = max(caps, default=0)
    for unit in units:
        if len(unit) > 1 and len(unit) > largest:
            names = ', '.join(unit)
            return 'family cannot sit together at one table: ' + names
    return 'no seating arrangement satisfies the capacity and keep-apart rules'


def seat_guests(
    capacities: Any,
    guests: Any,
    families: Any = None,
    avoid: Any = None,
    declined: Any = None,
) -> dict[str, list[str]]:
    '''Assign attending guests to tables; returns table name to sorted guest list.

    Raises ValueError (seating nobody) when the rules cannot all be met.
    '''
    tables = _parse_capacities(capacities)
    guest_list = _names(guests, 'guest')
    if len(set(guest_list)) != len(guest_list):
        raise ValueError('guest names must be unique')
    guest_set = set(guest_list)
    declined_names = set(_parse_declined(declined, guest_set))
    family_groups = _parse_families(families, guest_set)
    avoid_pairs = _parse_avoid(avoid, guest_set)
    attending = [name for name in guest_list if name not in declined_names]
    total_seats = sum(capacity for _, capacity in tables)
    if len(attending) > total_seats:
        raise ValueError(f'{len(attending)} attending guests but only {total_seats} seats')
    units, conflicts = _build_units(attending, family_groups, avoid_pairs)
    solver_order = sorted(range(len(tables)), key=lambda i: (-tables[i][1], tables[i][0]))
    caps = [tables[i][1] for i in solver_order]
    sizes = [len(unit) for unit in units]
    placement = _solve(sizes, conflicts, caps)
    if placement is None:
        raise ValueError(_failure_reason(units, caps))
    result: dict[str, list[str]] = {name: [] for name, _ in tables}
    for unit_index, slot in enumerate(placement):
        table_name = tables[solver_order[slot]][0]
        result[table_name].extend(units[unit_index])
    return {name: sorted(members) for name, members in result.items()}


def format_table_list(plan: Any) -> str:
    '''Render a seating plan as one line per table, sorted by table name.'''
    if not isinstance(plan, Mapping):
        raise ValueError('plan must be a mapping of table name to guests')
    lines: list[str] = []
    for table in sorted(_as_name(key, 'table name') for key in plan):
        ordered = sorted(_names(plan[table], 'guest'))
        if ordered:
            lines.append(table + ': ' + ', '.join(ordered))
        else:
            lines.append(table + ':')
    return '\n'.join(lines)
