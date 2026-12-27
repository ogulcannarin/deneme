from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

SLOTS = ('day', 'night')
_TOLERANCE = 1e-9


def _check_positive_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + ' must be a number')
    number = float(value)
    if not number > 0:
        raise ValueError(name + ' must be greater than 0')
    return number


class Scene:
    def __init__(
        self,
        id: str,
        hours: float,
        actors: Iterable[str],
        location: str,
        time_of_day: str,
        outdoor: bool,
    ) -> None:
        self.id = id
        self.hours = _check_positive_number(hours, 'hours')
        if isinstance(actors, str):
            raise TypeError('actors must be a collection of names, not a string')
        self.actors = frozenset(actors)
        if time_of_day not in SLOTS:
            raise ValueError('time_of_day must be day or night')
        self.location = location
        self.time_of_day = time_of_day
        self.outdoor = bool(outdoor)


def _normalize_days(days: Iterable[Any]) -> list[tuple[int, str]]:
    normalized: list[tuple[int, str]] = []
    seen: set[tuple[int, str]] = set()
    for item in days:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError('each day must be a (day_number, slot) pair')
        day, slot = item
        if isinstance(day, bool) or not isinstance(day, int):
            raise TypeError('day_number must be an int')
        if slot not in SLOTS:
            raise ValueError('slot must be day or night')
        key = (day, slot)
        if key not in seen:
            seen.add(key)
            normalized.append(key)
    return normalized


def _normalize_availability(table: Any, name: str) -> dict[Any, frozenset[int]]:
    if table is None:
        return {}
    if not isinstance(table, Mapping):
        raise TypeError(name + ' must be a mapping')
    return {key: frozenset(days) for key, days in table.items()}


def schedule(
    scenes: Iterable[Scene],
    actor_days: Any,
    location_days: Any,
    day_limit_hours: float,
    days: Iterable[Any],
    bad_weather_days: Any,
) -> tuple[dict[int, list[str]], list[str]]:
    scene_list = list(scenes)
    for scene in scene_list:
        if not isinstance(scene, Scene):
            raise TypeError('scenes must contain Scene objects')
    seen_ids: set[Any] = set()
    for scene in scene_list:
        if scene.id in seen_ids:
            raise ValueError('duplicate scene id: ' + repr(scene.id))
        seen_ids.add(scene.id)

    limit = _check_positive_number(day_limit_hours, 'day_limit_hours')
    slots = _normalize_days(days)
    bad = set() if bad_weather_days is None else set(bad_weather_days)
    actor_avail = _normalize_availability(actor_days, 'actor_days')
    location_avail = _normalize_availability(location_days, 'location_days')
    empty: frozenset[int] = frozenset()
    ordered_slots = sorted(slots, key=lambda item: item[0])

    options: list[list[tuple[int, str]]] = []
    for scene in scene_list:
        free_days = location_avail.get(scene.location, empty)
        scene_options: list[tuple[int, str]] = []
        for day, slot in ordered_slots:
            if slot != scene.time_of_day:
                continue
            if day not in free_days:
                continue
            if scene.outdoor and day in bad:
                continue
            if any(day not in actor_avail.get(actor, empty) for actor in scene.actors):
                continue
            if scene.hours > limit + _TOLERANCE:
                continue
            scene_options.append((day, slot))
        options.append(scene_options)

    count = len(scene_list)
    placeable_suffix = [0] * (count + 1)
    for index in range(count - 1, -1, -1):
        placeable_suffix[index] = placeable_suffix[index + 1] + (1 if options[index] else 0)

    hours_used: dict[int, float] = {}
    actor_load: dict[tuple[Any, int], int] = {}
    current: list[tuple[int, str] | None] = [None] * count
    best: dict[str, Any] = {
        'placed': -1,
        'cost': 0,
        'assignment': [None] * count,
    }

    def search(index: int, placed: int, cost: int) -> None:
        if best['placed'] >= 0:
            optimistic = placed + placeable_suffix[index]
            if optimistic < best['placed']:
                return
            if optimistic == best['placed'] and cost >= best['cost']:
                return
        if index == count:
            best['placed'] = placed
            best['cost'] = cost
            best['assignment'] = list(current)
            return

        scene = scene_list[index]
        for day, slot in options[index]:
            used = hours_used.get(day, 0.0)
            if used + scene.hours > limit + _TOLERANCE:
                continue
            added = 0
            for actor in scene.actors:
                key = (actor, day)
                if key not in actor_load:
                    actor_load[key] = 0
                    added += 1
                actor_load[key] += 1
            hours_used[day] = used + scene.hours
            current[index] = (day, slot)

            search(index + 1, placed + 1, cost + added)

            current[index] = None
            hours_used[day] = used
            for actor in scene.actors:
                key = (actor, day)
                actor_load[key] -= 1
                if actor_load[key] == 0:
                    del actor_load[key]

        search(index + 1, placed, cost)

    search(0, 0, 0)

    plan: dict[int, list[str]] = {}
    unplaced: list[Any] = []
    for scene, placement in zip(scene_list, best['assignment']):
        if placement is None:
            unplaced.append(scene.id)
        else:
            plan.setdefault(placement[0], []).append(scene.id)
    ordered_plan = {day: plan[day] for day in sorted(plan)}
    return ordered_plan, unplaced
