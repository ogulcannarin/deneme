'''In-memory package dependency resolver.

resolve(requested, index) picks the newest versions that can coexist. Requested
packages are processed in request order with backtracking, and the result
always carries an installation order in which dependencies come before their
dependents.
'''

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Optional

_VERSION_RE = re.compile('[0-9]+(?:[.][0-9]+)*')
_CLAUSE_RE = re.compile('(==|!=|>=|<=|>|<)? *(.+)')
_EQ = '=='


@dataclass(frozen=True)
class ResolveResult:
    '''Result of resolve: versions is None on failure, error is None on success.'''

    versions: Optional[dict[str, str]]
    error: Optional[str]
    order: list[str]


@dataclass(frozen=True)
class Clause:
    op: str
    version: tuple[int, ...]


@dataclass(frozen=True)
class Requirement:
    source: Optional[str]
    target: str
    text: str
    clauses: tuple[Clause, ...]


@dataclass(frozen=True)
class Candidate:
    version: tuple[int, ...]
    text: str
    requirements: tuple[Requirement, ...]


def parse_version(value: Any) -> tuple[int, ...]:
    '''Parse a dotted numeric version into a canonical integer tuple.

    Trailing zero components are dropped so that 1.0 and 1.0.0 compare equal.
    '''
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise TypeError('version must be a string, got ' + type(value).__name__)
    text = str(value).strip()
    if _VERSION_RE.fullmatch(text) is None:
        raise ValueError('invalid version: ' + repr(text))
    parts = [int(part) for part in text.split('.')]
    while parts and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def parse_constraint(text: Any) -> tuple[Clause, ...]:
    '''Parse a constraint such as >=1.0.0,<2.0.0 or 1.0.0 into clauses.'''
    if text is None:
        return ()
    if not isinstance(text, str):
        raise TypeError('constraint must be a string, got ' + type(text).__name__)
    stripped = text.strip()
    if not stripped:
        return ()
    clauses = []
    for piece in stripped.split(','):
        part = piece.strip()
        match = _CLAUSE_RE.fullmatch(part) if part else None
        if match is None:
            raise ValueError('invalid constraint: ' + repr(text))
        op = match.group(1) or _EQ
        clauses.append(Clause(op, parse_version(match.group(2))))
    return tuple(clauses)


def _holds(version: tuple[int, ...], clause: Clause) -> bool:
    target = clause.version
    if clause.op == '==':
        return version == target
    if clause.op == '!=':
        return version != target
    if clause.op == '>=':
        return version >= target
    if clause.op == '<=':
        return version <= target
    if clause.op == '>':
        return version > target
    return version < target


def satisfies(version: tuple[int, ...], clauses: Iterable[Clause]) -> bool:
    '''Return True when the parsed version satisfies every clause.'''
    return all(_holds(version, clause) for clause in clauses)


def _normalize_name(value: Any) -> str:
    if not isinstance(value, str):
        raise TypeError('package name must be a string, got ' + type(value).__name__)
    name = value.strip()
    if not name:
        raise ValueError('package name must not be empty')
    return name


def _text(value: Any) -> str:
    if value is None:
        return ''
    if not isinstance(value, str):
        raise TypeError('constraint must be a string, got ' + type(value).__name__)
    return value.strip()


def _pair(entry: Any) -> tuple[Any, Any]:
    if isinstance(entry, str):
        return entry, None
    if isinstance(entry, (tuple, list)) and len(entry) == 2:
        return entry[0], entry[1]
    raise ValueError('expected a name or a (name, constraint) pair, got ' + repr(entry))


def _pairs(value: Any) -> list[tuple[Any, Any]]:
    if value is None:
        return []
    if isinstance(value, str):
        raise TypeError('expected a mapping or a list of pairs, got a string')
    if isinstance(value, Mapping):
        return list(value.items())
    if isinstance(value, Iterable):
        return [_pair(entry) for entry in value]
    raise TypeError('expected a mapping or an iterable, got ' + type(value).__name__)


def _normalize_requested(requested: Any) -> list[tuple[str, str]]:
    if isinstance(requested, str):
        items = [(requested, None)]
    else:
        items = _pairs(requested)
    return [(_normalize_name(name), _text(text)) for name, text in items]


def _normalize_index(index: Any) -> dict[str, list[Candidate]]:
    if not isinstance(index, Mapping):
        raise TypeError('index must be a mapping of package name to versions')
    catalog: dict[str, list[Candidate]] = {}
    for raw_name, raw_versions in index.items():
        name = _normalize_name(raw_name)
        if name in catalog:
            raise ValueError('duplicate package in index: ' + name)
        if raw_versions is None:
            raw_versions = {}
        if not isinstance(raw_versions, Mapping):
            raise TypeError('versions of ' + name + ' must be a mapping')
        seen: dict[tuple[int, ...], Candidate] = {}
        for raw_version, raw_deps in raw_versions.items():
            version = parse_version(raw_version)
            if version in seen:
                raise ValueError('duplicate version ' + str(raw_version).strip() + ' of ' + name)
            requirements = []
            for dep_raw_name, dep_raw_text in _pairs(raw_deps):
                dep_name = _normalize_name(dep_raw_name)
                dep_text = _text(dep_raw_text)
                requirements.append(Requirement(name, dep_name, dep_text, parse_constraint(dep_text)))
            seen[version] = Candidate(version, str(raw_version).strip(), tuple(requirements))
        catalog[name] = sorted(seen.values(), key=lambda cand: cand.version, reverse=True)
    return catalog


def _describe(requirements: list[Requirement]) -> str:
    parts = []
    for req in requirements:
        who = 'the request' if req.source is None else req.source
        what = req.text if req.text else 'any version'
        parts.append(who + ' needs ' + req.target + ' ' + what)
    return '; '.join(parts)


def _topological_order(roots: list[str], deps_of: Callable[[str], list[str]]) -> list[str]:
    '''Post-order DFS: every dependency is emitted before its dependents, once each.

    Back-edges of cycles are skipped, so cyclic graphs still yield a finite order.
    '''
    order: list[str] = []
    state: dict[str, int] = {}
    for root in roots:
        if root in state:
            continue
        state[root] = 1
        stack = [(root, iter(deps_of(root)))]
        while stack:
            node, children = stack[-1]
            for child in children:
                if child not in state:
                    state[child] = 1
                    stack.append((child, iter(deps_of(child))))
                    break
            else:
                stack.pop()
                state[node] = 2
                order.append(node)
    return order


class _Solver:
    '''Backtracking search over package versions with a failure memo.'''

    def __init__(self, catalog: dict[str, list[Candidate]]) -> None:
        self._catalog = catalog
        self._failed: set = set()
        self.diagnostic: Optional[str] = None

    def solve(self, requirements: list[Requirement], order: list[str]) -> Optional[dict[str, Candidate]]:
        return self._search({}, order, requirements)

    def _note(self, message: str) -> None:
        if self.diagnostic is None:
            self.diagnostic = message

    def _search(
        self,
        assigned: dict[str, Candidate],
        order: list[str],
        requirements: list[Requirement],
    ) -> Optional[dict[str, Candidate]]:
        pending = [name for name in order if name not in assigned]
        if not pending:
            return assigned
        key = frozenset((name, cand.version) for name, cand in assigned.items())
        if key in self._failed:
            return None
        name = pending[0]
        relevant = [req for req in requirements if req.target == name]
        candidates = self._catalog.get(name, [])
        if not candidates:
            self._note('no version of ' + name + ' is available: ' + _describe(relevant))
            self._failed.add(key)
            return None
        viable = [
            cand for cand in candidates
            if all(satisfies(cand.version, req.clauses) for req in relevant)
        ]
        if not viable:
            self._note('no version of ' + name + ' satisfies: ' + _describe(relevant))
        for candidate in viable:
            found = self._try(name, candidate, assigned, order, requirements)
            if found is not None:
                return found
        self._failed.add(key)
        return None

    def _try(
        self,
        name: str,
        candidate: Candidate,
        assigned: dict[str, Candidate],
        order: list[str],
        requirements: list[Requirement],
    ) -> Optional[dict[str, Candidate]]:
        new_assigned = dict(assigned)
        new_assigned[name] = candidate
        new_requirements = requirements + list(candidate.requirements)
        for req in candidate.requirements:
            chosen = new_assigned.get(req.target)
            if chosen is not None and not satisfies(chosen.version, req.clauses):
                related = [r for r in new_requirements if r.target == req.target]
                self._note(
                    name + ' ' + candidate.text + ' conflicts with ' + req.target
                    + ': ' + _describe(related)
                )
                return None
        new_order = list(order)
        for req in candidate.requirements:
            if req.target not in new_order:
                new_order.append(req.target)
        return self._search(new_assigned, new_order, new_requirements)


def resolve(requested: Any, index: Any) -> ResolveResult:
    '''Select the newest mutually compatible versions for requested packages.

    requested: dict of name to constraint, list of names, or list of (name, constraint) pairs.
    index: dict of name to {version: {dependency name: constraint}}.
    '''
    try:
        request_items = _normalize_requested(requested)
        catalog = _normalize_index(index)
        records = [
            Requirement(None, name, text, parse_constraint(text))
            for name, text in request_items
        ]
    except (TypeError, ValueError) as exc:
        return ResolveResult(versions=None, error=str(exc), order=[])

    roots = list(dict.fromkeys(name for name, _ in request_items))
    solver = _Solver(catalog)
    solution = solver.solve(records, roots)

    if solution is not None:
        versions = {name: cand.text for name, cand in solution.items()}

        def chosen_deps(name: str) -> list[str]:
            return [req.target for req in solution[name].requirements]

        order = _topological_order(roots, chosen_deps)
        return ResolveResult(versions=versions, error=None, order=order)

    def newest_deps(name: str) -> list[str]:
        candidates = catalog.get(name, [])
        if not candidates:
            return []
        return [req.target for req in candidates[0].requirements]

    order = _topological_order(roots, newest_deps)
    reason = solver.diagnostic or 'no compatible set of versions exists'
    return ResolveResult(
        versions=None,
        error='Cannot resolve dependencies: ' + reason,
        order=order,
    )
