from __future__ import annotations


def _build(links: list[tuple[str, str]]) -> tuple[set[str], list[tuple[str, str]], dict[str, list[tuple[str, int]]]]:
    devices: set[str] = set()
    edges: list[tuple[str, str]] = []
    adj: dict[str, list[tuple[str, int]]] = {}
    for link in links:
        a, b = link[0], link[1]
        devices.add(a)
        devices.add(b)
        if a == b:
            continue
        eid = len(edges)
        edges.append((a, b))
        adj.setdefault(a, []).append((b, eid))
        adj.setdefault(b, []).append((a, eid))
    return devices, edges, adj


def _analyse(
    links: list[tuple[str, str]],
) -> tuple[set[str], list[tuple[str, str]], dict[str, list[tuple[str, int]]], set[int], set[str]]:
    devices, edges, adj = _build(links)
    disc: dict[str, int] = {}
    low: dict[str, int] = {}
    bridge_ids: set[int] = set()
    arts: set[str] = set()
    timer = 0
    for root in sorted(devices):
        if root in disc:
            continue
        disc[root] = timer
        low[root] = timer
        timer += 1
        root_children = 0
        stack: list[tuple[str, int, object]] = [(root, -1, iter(adj.get(root, [])))]
        while stack:
            v, _pe, it = stack[-1]
            descended = False
            for w, eid in it:  # type: ignore[attr-defined]
                if eid == _pe:
                    continue
                if w in disc:
                    if disc[w] < low[v]:
                        low[v] = disc[w]
                else:
                    disc[w] = timer
                    low[w] = timer
                    timer += 1
                    if v == root:
                        root_children += 1
                    stack.append((w, eid, iter(adj.get(w, []))))
                    descended = True
                    break
            if descended:
                continue
            v, pe, _it = stack.pop()
            if stack:
                p = stack[-1][0]
                if low[v] < low[p]:
                    low[p] = low[v]
                if low[v] > disc[p]:
                    bridge_ids.add(pe)
                if p != root and low[v] >= disc[p]:
                    arts.add(p)
        if root_children >= 2:
            arts.add(root)
    return devices, edges, adj, bridge_ids, arts


def critical_links(links: list[tuple[str, str]]) -> list[tuple[str, str]]:
    _devices, edges, _adj, bridge_ids, _arts = _analyse(links)
    result: list[tuple[str, str]] = []
    for eid in bridge_ids:
        a, b = edges[eid]
        result.append((min(a, b), max(a, b)))
    result.sort()
    return result


def critical_devices(links: list[tuple[str, str]]) -> list[str]:
    _devices, _edges, _adj, _bridges, arts = _analyse(links)
    return sorted(arts)


def safe_groups(links: list[tuple[str, str]]) -> list[list[str]]:
    devices, edges, adj, bridge_ids, _arts = _analyse(links)
    visited: set[str] = set()
    groups: list[list[str]] = []
    for start in sorted(devices):
        if start in visited:
            continue
        visited.add(start)
        component: list[str] = []
        todo: list[str] = [start]
        while todo:
            v = todo.pop()
            component.append(v)
            for w, eid in adj.get(v, []):
                if eid in bridge_ids or w in visited:
                    continue
                visited.add(w)
                todo.append(w)
        component.sort()
        groups.append(component)
    groups.sort(key=lambda g: g[0])
    return groups
