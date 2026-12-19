"""Role-based permission book with inherited roles and nearest-distance rules."""

from __future__ import annotations

_LOWER: frozenset[str] = frozenset("abcdefghijklmnopqrstuvwxyz")


def _is_name_part(part: str) -> bool:
    return len(part) > 0 and all(ch in _LOWER for ch in part)


def _validate_permission(permission: str) -> None:
    if not isinstance(permission, str):
        raise ValueError(f"permission must be a string, got {type(permission).__name__}")
    parts = permission.split(":")
    if len(parts) != 2 or not _is_name_part(parts[0]) or not _is_name_part(parts[1]):
        raise ValueError(f"invalid permission name: {permission!r}")


def _validate_pattern(pattern: str) -> None:
    if not isinstance(pattern, str):
        raise ValueError(f"pattern must be a string, got {type(pattern).__name__}")
    if pattern == "*":
        return
    parts = pattern.split(":")
    if len(parts) != 2 or not _is_name_part(parts[0]):
        raise ValueError(f"invalid rule pattern: {pattern!r}")
    if parts[1] == "*":
        return
    if not _is_name_part(parts[1]):
        raise ValueError(f"invalid rule pattern: {pattern!r}")


def _pattern_matches(pattern: str, permission: str) -> bool:
    if pattern == "*" or pattern == permission:
        return True
    if pattern.endswith(":*"):
        return permission.split(":", 1)[0] == pattern[:-2]
    return False


class PermissionBook:
    """In-memory role-based permission book."""

    def __init__(self) -> None:
        self._parents: dict[str, set[str]] = {}
        self._rules: dict[str, dict[str, bool]] = {}
        self._user_roles: dict[str, set[str]] = {}
        self._ever_assigned: set[str] = set()

    def _require_role(self, role: str) -> None:
        if role not in self._parents:
            raise KeyError(role)

    def _reaches(self, start: str, target: str) -> bool:
        seen: set[str] = {start}
        stack: list[str] = [start]
        while stack:
            current = stack.pop()
            if current == target:
                return True
            for nxt in self._parents[current]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return False

    def add_role(self, name: str, parents: tuple[str, ...] = ()) -> None:
        if name in self._parents:
            raise ValueError(f"role already exists: {name!r}")
        parent_set = set(parents)
        for parent in parent_set:
            self._require_role(parent)
        self._parents[name] = parent_set
        self._rules[name] = {}

    def add_parent(self, role: str, parent: str) -> None:
        self._require_role(role)
        self._require_role(parent)
        if parent == role or self._reaches(parent, role):
            raise ValueError(f"adding parent {parent!r} to {role!r} would create a cycle")
        self._parents[role].add(parent)

    def set_rule(self, role: str, pattern: str, allow: bool) -> None:
        _validate_pattern(pattern)
        self._require_role(role)
        self._rules[role][pattern] = bool(allow)

    def clear_rule(self, role: str, pattern: str) -> bool:
        _validate_pattern(pattern)
        self._require_role(role)
        rules = self._rules[role]
        if pattern in rules:
            del rules[pattern]
            return True
        return False

    def assign(self, user: str, role: str) -> None:
        self._require_role(role)
        self._user_roles.setdefault(user, set()).add(role)
        self._ever_assigned.add(user)

    def unassign(self, user: str, role: str) -> bool:
        self._require_role(role)
        roles = self._user_roles.get(user)
        if roles is None or role not in roles:
            return False
        roles.discard(role)
        return True

    def can(self, user: str, permission: str) -> bool:
        _validate_permission(permission)
        direct = self._user_roles.get(user)
        if not direct:
            return False
        frontier: set[str] = set(direct)
        visited: set[str] = set(frontier)
        while frontier:
            matched = False
            denied = False
            for role in frontier:
                for pattern, allow in self._rules[role].items():
                    if _pattern_matches(pattern, permission):
                        matched = True
                        if not allow:
                            denied = True
            if matched:
                return not denied
            nxt: set[str] = set()
            for role in frontier:
                for parent in self._parents[role]:
                    if parent not in visited:
                        visited.add(parent)
                        nxt.add(parent)
            frontier = nxt
        return False

    def who_can(self, permission: str) -> list[str]:
        _validate_permission(permission)
        return sorted(user for user in self._ever_assigned if self.can(user, permission))
