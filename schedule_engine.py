'''Project calendar engine with person capacity, leaves and delays.'''
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any, Optional


def _as_pairs(tasks: Any) -> list[tuple[Any, Any]]:
    if isinstance(tasks, Mapping):
        return list(tasks.items())
    if isinstance(tasks, (str, bytes)) or not isinstance(tasks, Iterable):
        raise ValueError('tasks must be a mapping of task id to task spec')
    pairs: list[tuple[Any, Any]] = []
    for item in tasks:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError('task entries must be (id, spec) pairs')
        pairs.append((item[0], item[1]))
    return pairs


def _parse_spec(task_id: str, spec: Any) -> tuple[int, tuple[str, ...], str]:
    if not isinstance(spec, (tuple, list)) or len(spec) != 3:
        raise ValueError('task spec for ' + repr(task_id) + ' must have 3 elements')
    duration: Optional[int] = None
    deps: Optional[tuple[str, ...]] = None
    person: Optional[str] = None
    for item in spec:
        if isinstance(item, bool):
            raise ValueError('task spec for ' + repr(task_id) + ' contains a bool')
        if isinstance(item, int):
            if duration is not None:
                raise ValueError('task spec for ' + repr(task_id) + ' has two durations')
            duration = item
        elif isinstance(item, str):
            if person is not None:
                raise ValueError('task spec for ' + repr(task_id) + ' has two persons')
            person = item
        elif isinstance(item, (tuple, list)):
            if deps is not None:
                raise ValueError('task spec for ' + repr(task_id) + ' has two dependency lists')
            for dep in item:
                if not isinstance(dep, str):
                    raise ValueError('dependency ids must be str')
            deps = tuple(item)
        else:
            raise ValueError('unsupported value in task spec for ' + repr(task_id))
    if duration is None or deps is None or person is None:
        raise ValueError('task spec for ' + repr(task_id) + ' must contain duration, dependencies and person')
    if duration < 0:
        raise ValueError('duration of ' + repr(task_id) + ' must be non-negative')
    return duration, deps, person


def _check_acyclic(deps: Mapping[str, tuple[str, ...]]) -> None:
    pending: dict[str, set[str]] = {t: set(d) for t, d in deps.items()}
    resolved: set[str] = set()
    while pending:
        ready = [t for t in sorted(pending) if pending[t] <= resolved]
        if not ready:
            raise ValueError('dependency cycle detected among: ' + ', '.join(sorted(pending)))
        for t in ready:
            resolved.add(t)
            del pending[t]


def _check_day(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + ' must be an int')
    if value < 0:
        raise ValueError(name + ' must be non-negative')
    return value


class Scheduler:
    '''Serial, person-constrained project scheduler on integer day numbers.'''

    def __init__(self, tasks: Any) -> None:
        self._durations: dict[str, int] = {}
        self._deps: dict[str, tuple[str, ...]] = {}
        self._persons: dict[str, str] = {}
        for task_id, spec in _as_pairs(tasks):
            if not isinstance(task_id, str):
                raise ValueError('task id must be a str')
            if task_id in self._durations:
                raise ValueError('duplicate task id: ' + repr(task_id))
            duration, deps, person = _parse_spec(task_id, spec)
            self._durations[task_id] = duration
            self._deps[task_id] = deps
            self._persons[task_id] = person
        self._order: list[str] = sorted(self._durations)
        for task_id in self._order:
            for dep in self._deps[task_id]:
                if dep not in self._durations:
                    raise KeyError('unknown dependency ' + repr(dep) + ' for task ' + repr(task_id))
                if dep == task_id:
                    raise ValueError('task ' + repr(task_id) + ' depends on itself')
        _check_acyclic(self._deps)
        self._extra: dict[str, int] = {t: 0 for t in self._order}
        self._leaves: dict[str, list[tuple[int, int]]] = {}

    def compute(self) -> dict[str, tuple[int, int]]:
        '''Return the full calendar as {task_id: (start_day, finish_day)}.'''
        return self._simulate()

    def project_finish(self) -> int:
        '''Return the day on which the last task finishes (0 for no tasks).'''
        return self._finish_of(self._simulate())

    def delay_task(self, task_id: str, extra_days: int) -> dict[str, tuple[int, int]]:
        if not isinstance(task_id, str) or task_id not in self._durations:
            raise KeyError('unknown task id: ' + repr(task_id))
        if isinstance(extra_days, bool) or not isinstance(extra_days, int):
            raise ValueError('extra_days must be an int')
        if extra_days < 0:
            raise ValueError('extra_days must be non-negative')
        self._extra[task_id] += extra_days
        return self.compute()

    def person_leave(self, person: str, first_day: int, last_day: int) -> dict[str, tuple[int, int]]:
        if not isinstance(person, str):
            raise ValueError('person must be a str')
        first = _check_day(first_day, 'first_day')
        last = _check_day(last_day, 'last_day')
        if last < first:
            raise ValueError('last_day must not be before first_day')
        self._leaves.setdefault(person, []).append((first, last))
        return self.compute()

    def critical_tasks(self) -> list[str]:
        '''Return sorted ids whose one-day extension increases the project finish.'''
        base = self._finish_of(self._simulate())
        critical: list[str] = []
        for task_id in self._order:
            extended = self._simulate({task_id: 1})
            if self._finish_of(extended) > base:
                critical.append(task_id)
        return sorted(critical)

    @staticmethod
    def _finish_of(schedule: Mapping[str, tuple[int, int]]) -> int:
        return max((finish for _, finish in schedule.values()), default=0)

    def _on_leave(self, person: str, day: int) -> bool:
        for first, last in self._leaves.get(person, []):
            if first <= day <= last:
                return True
        return False

    def _next_ready(
        self,
        task_ids: list[str],
        starts: Mapping[str, int],
        finishes: Mapping[str, int],
        day: int,
    ) -> Optional[str]:
        for task_id in task_ids:
            if task_id in starts:
                continue
            if all(dep in finishes and finishes[dep] <= day for dep in self._deps[task_id]):
                return task_id
        return None

    def _simulate(self, bonus: Optional[Mapping[str, int]] = None) -> dict[str, tuple[int, int]]:
        extra_bonus: Mapping[str, int] = bonus if bonus is not None else {}
        durations: dict[str, int] = {
            t: self._durations[t] + self._extra[t] + extra_bonus.get(t, 0) for t in self._order
        }
        persons = sorted(set(self._persons.values()))
        person_tasks: dict[str, list[str]] = {
            p: [t for t in self._order if self._persons[t] == p] for p in persons
        }
        starts: dict[str, int] = {}
        finishes: dict[str, int] = {}
        remaining: dict[str, int] = dict(durations)
        running: dict[str, Optional[str]] = {p: None for p in persons}
        unfinished: set[str] = set(self._order)
        last_leave = max((last for spans in self._leaves.values() for _, last in spans), default=0)
        limit = last_leave + sum(durations.values()) + 2
        day = 0
        while unfinished:
            if day > limit:
                raise RuntimeError('schedule did not converge')
            changed = True
            while changed:
                changed = False
                for p in persons:
                    if running[p] is not None or self._on_leave(p, day):
                        continue
                    tid = self._next_ready(person_tasks[p], starts, finishes, day)
                    if tid is None:
                        continue
                    changed = True
                    starts[tid] = day
                    if remaining[tid] == 0:
                        finishes[tid] = day
                        unfinished.discard(tid)
                    else:
                        running[p] = tid
            for p in persons:
                tid = running[p]
                if tid is None or self._on_leave(p, day):
                    continue
                remaining[tid] -= 1
                if remaining[tid] == 0:
                    finishes[tid] = day + 1
                    unfinished.discard(tid)
                    running[p] = None
            day += 1
        return {t: (starts[t], finishes[t]) for t in self._order}
