from typing import Any, Mapping, Optional


def _check_prefs(prefs: list[str], known: Mapping[str, Any], owner: str) -> None:
    if len(set(prefs)) != len(prefs):
        raise ValueError('duplicate name in preference list of ' + str(owner))
    for name in prefs:
        if name not in known:
            raise ValueError('undefined name ' + str(name) + ' in preference list of ' + str(owner))


def _validate(
    students: Mapping[str, list[str]],
    mentors: Mapping[str, tuple[int, list[str]]],
) -> None:
    for mentor, (capacity, prefs) in mentors.items():
        if capacity < 0:
            raise ValueError('negative capacity for mentor ' + str(mentor))
        _check_prefs(prefs, students, mentor)
    for student, prefs in students.items():
        _check_prefs(prefs, mentors, student)


def _mutual(
    students: Mapping[str, list[str]],
    mentors: Mapping[str, tuple[int, list[str]]],
) -> dict[str, list[str]]:
    listed = {m: set(value[1]) for m, value in mentors.items()}
    return {s: [m for m in prefs if s in listed[m]] for s, prefs in students.items()}


def _mentor_ranks(
    mentors: Mapping[str, tuple[int, list[str]]],
) -> dict[str, dict[str, int]]:
    return {m: {s: i for i, s in enumerate(value[1])} for m, value in mentors.items()}


def match(
    students: Mapping[str, list[str]],
    mentors: Mapping[str, tuple[int, list[str]]],
) -> dict[str, Optional[str]]:
    _validate(students, mentors)
    possible = _mutual(students, mentors)
    capacity = {m: value[0] for m, value in mentors.items()}
    ranks = _mentor_ranks(mentors)
    held: dict[str, list[str]] = {m: [] for m in mentors}
    next_index = {s: 0 for s in students}
    free = list(students)

    while free:
        s = free.pop()
        options = possible[s]
        while next_index[s] < len(options):
            m = options[next_index[s]]
            next_index[s] += 1
            if capacity[m] == 0:
                continue
            held[m].append(s)
            if len(held[m]) <= capacity[m]:
                break
            m_ranks = ranks[m]
            worst = max(held[m], key=lambda x: m_ranks[x])
            held[m] = [x for x in held[m] if x != worst]
            if worst != s:
                free.append(worst)
                break

    result: dict[str, Optional[str]] = {s: None for s in students}
    for m, group in held.items():
        for s in group:
            result[s] = m
    return result


def blocking_pairs(
    students: Mapping[str, list[str]],
    mentors: Mapping[str, tuple[int, list[str]]],
    assignment: Mapping[str, Optional[str]],
) -> list[tuple[str, str]]:
    _validate(students, mentors)
    possible = _mutual(students, mentors)
    capacity = {m: value[0] for m, value in mentors.items()}
    ranks = _mentor_ranks(mentors)
    student_ranks = {
        s: {m: i for i, m in enumerate(prefs)} for s, prefs in students.items()
    }
    current = {s: assignment.get(s) for s in students}
    held_by: dict[str, list[str]] = {}
    for s in students:
        cur = current[s]
        if cur is not None:
            held_by.setdefault(cur, []).append(s)

    pairs: list[tuple[str, str]] = []
    for s in students:
        cur = current[s]
        s_ranks = student_ranks[s]
        for m in possible[s]:
            if cur == m:
                continue
            if cur is not None and cur in s_ranks and s_ranks[cur] < s_ranks[m]:
                continue
            group = held_by.get(m, [])
            if len(group) < capacity[m]:
                pairs.append((s, m))
                continue
            m_ranks = ranks[m]
            fallback = len(mentors[m][1])
            if any(m_ranks[s] < m_ranks.get(x, fallback) for x in group):
                pairs.append((s, m))
    return sorted(pairs)
