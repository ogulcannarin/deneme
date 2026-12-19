'''Bounded-worker build job planner using only the standard library.

Public API: plan(jobs, workers), makespan(schedule), critical_length(jobs).
Jobs are given as a dict mapping a job name to a (duration, dependency names) pair.
'''

import heapq


def _validate_workers(workers: object) -> None:
    if isinstance(workers, bool) or not isinstance(workers, int):
        raise ValueError('workers must be an integer')
    if workers < 1:
        raise ValueError('workers must be at least 1')


def _validate_jobs(
    jobs: object,
) -> tuple[dict[str, int], dict[str, set[str]], dict[str, list[str]], list[str]]:
    if not isinstance(jobs, dict):
        raise ValueError('jobs must be a dict')

    durations: dict[str, int] = {}
    deps_of: dict[str, set[str]] = {}
    for name, spec in jobs.items():
        if not isinstance(name, str):
            raise ValueError('job names must be strings')
        if not isinstance(spec, (tuple, list)) or len(spec) != 2:
            raise ValueError(f'job {name!r} must be a (duration, dependencies) pair')
        duration, deps = spec
        if isinstance(duration, bool) or not isinstance(duration, int) or duration < 1:
            raise ValueError(f'job {name!r} duration must be a positive integer')
        if not isinstance(deps, (list, tuple, set, frozenset)):
            raise ValueError(f'job {name!r} dependencies must be a list of job names')

        dep_set: set[str] = set()
        for dep in deps:
            if not isinstance(dep, str):
                raise ValueError(f'job {name!r} has a non-string dependency')
            if dep == name:
                raise ValueError(f'job {name!r} depends on itself')
            if dep not in jobs:
                raise ValueError(f'job {name!r} depends on unknown job {dep!r}')
            dep_set.add(dep)

        durations[name] = duration
        deps_of[name] = dep_set

    dependents: dict[str, list[str]] = {name: [] for name in durations}
    indegree: dict[str, int] = {}
    for name, dep_set in deps_of.items():
        indegree[name] = len(dep_set)
        for dep in dep_set:
            dependents[dep].append(name)

    # Kahn's algorithm: a node is emitted only after all of its dependencies.
    queue = [name for name in durations if indegree[name] == 0]
    order: list[str] = []
    while queue:
        node = queue.pop()
        order.append(node)
        for child in dependents[node]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)

    if len(order) != len(durations):
        raise ValueError('job dependencies contain a cycle')

    return durations, deps_of, dependents, order


def plan(
    jobs: dict[str, tuple[int, list[str]]],
    workers: int,
) -> dict[str, tuple[int, int]]:
    '''Return (start, end) for every job under a list schedule with bounded workers.'''
    _validate_workers(workers)
    durations, deps_of, dependents, _ = _validate_jobs(jobs)

    remaining: dict[str, int] = {name: len(deps) for name, deps in deps_of.items()}
    # Ready heap ordered by (-duration, name): longest first, then alphabetical.
    ready: list[tuple[int, str]] = []
    for name, count in remaining.items():
        if count == 0:
            heapq.heappush(ready, (-durations[name], name))

    running: list[tuple[int, str]] = []
    schedule: dict[str, tuple[int, int]] = {}
    idle = workers
    now = 0

    while ready or running:
        while idle > 0 and ready:
            neg_duration, name = heapq.heappop(ready)
            duration = -neg_duration
            end = now + duration
            schedule[name] = (now, end)
            heapq.heappush(running, (end, name))
            idle -= 1

        if not running:
            break

        # Advance time to the next finish event and release everything finishing then.
        now = running[0][0]
        while running and running[0][0] == now:
            _, finished = heapq.heappop(running)
            idle += 1
            for child in dependents[finished]:
                remaining[child] -= 1
                if remaining[child] == 0:
                    heapq.heappush(ready, (-durations[child], child))

    return schedule


def makespan(schedule: dict[str, tuple[int, int]]) -> int:
    '''Return the latest end time in the schedule, or 0 when it is empty.'''
    return max((end for _, end in schedule.values()), default=0)


def critical_length(jobs: dict[str, tuple[int, list[str]]]) -> int:
    '''Return the longest dependency-chain duration sum with unlimited workers.'''
    durations, deps_of, _, order = _validate_jobs(jobs)
    longest: dict[str, int] = {}
    for name in order:
        before = max((longest[dep] for dep in deps_of[name]), default=0)
        longest[name] = before + durations[name]
    return max(longest.values(), default=0)
