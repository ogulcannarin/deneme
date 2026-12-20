"""Standard-library robots.txt parser with group selection and longest-match rules."""

import math


class _Group:
    """A robots.txt group: agent names, (is_allow, value) rules and raw crawl-delay values."""

    def __init__(self) -> None:
        self.agents: list[str] = []
        self.rules: list[tuple[bool, str]] = []
        self.delays: list[str] = []


def _strip_comment(line: str) -> str:
    idx = line.find("#")
    if idx >= 0:
        line = line[:idx]
    return line.strip()


def _parse_delay(raw: str) -> float | None:
    try:
        value = float(raw)
    except ValueError:
        return None
    if not math.isfinite(value) or value < 0:
        return None
    return value


def _pattern_matches(value: str, path: str) -> bool:
    """Match a robots rule value against path from its start, supporting '*' and trailing '$'."""
    anchored = value.endswith("$")
    body = value[:-1] if anchored else value
    parts = body.split("*")
    first = parts[0]
    if not path.startswith(first):
        return False
    pos = len(first)
    if len(parts) == 1:
        return len(path) == pos if anchored else True
    for part in parts[1:-1]:
        idx = path.find(part, pos)
        if idx < 0:
            return False
        pos = idx + len(part)
    last = parts[-1]
    if anchored:
        return len(path) - len(last) >= pos and path.endswith(last)
    return path.find(last, pos) >= 0


class RobotsRules:
    """Parsed robots.txt rules that answer access and crawl-delay queries."""

    def __init__(
        self,
        groups: list[_Group] | None = None,
        sitemaps: list[str] | None = None,
    ) -> None:
        self._groups: list[_Group] = groups if groups is not None else []
        self.sitemaps: list[str] = sitemaps if sitemaps is not None else []

    def _select(self, agent: str) -> list[_Group]:
        browser = agent.casefold()
        best_name: str | None = None
        best_len = -1
        for group in self._groups:
            for name in group.agents:
                if name == "*":
                    continue
                if browser.startswith(name) and len(name) > best_len:
                    best_len = len(name)
                    best_name = name
        if best_name is not None:
            return [g for g in self._groups if best_name in g.agents]
        return [g for g in self._groups if "*" in g.agents]

    def allowed(self, agent: str, path: str) -> bool:
        """Return True if agent may fetch path under the parsed rules."""
        best_len = -1
        best_allow = True
        for group in self._select(agent):
            for is_allow, value in group.rules:
                if not value:
                    continue
                if not _pattern_matches(value, path):
                    continue
                length = len(value)
                if length > best_len or (length == best_len and is_allow):
                    best_len = length
                    best_allow = is_allow
        if best_len < 0:
            return True
        return best_allow

    def crawl_delay(self, agent: str) -> float | None:
        """Return the first valid, non-negative Crawl-delay for agent, or None."""
        for group in self._select(agent):
            for raw in group.delays:
                value = _parse_delay(raw)
                if value is not None:
                    return value
        return None


def parse_robots(text: str) -> RobotsRules:
    """Parse robots.txt text into a RobotsRules object."""
    groups: list[_Group] = []
    sitemaps: list[str] = []
    current: _Group | None = None
    in_agent_block = False

    for raw_line in text.splitlines():
        line = _strip_comment(raw_line)
        if ":" not in line:
            continue
        field, value = line.split(":", 1)
        field = field.strip().casefold()
        value = value.strip()

        if field == "user-agent":
            if current is None or not in_agent_block:
                current = _Group()
                groups.append(current)
            current.agents.append(value.casefold())
            in_agent_block = True
        elif field in ("allow", "disallow"):
            in_agent_block = False
            if current is not None:
                current.rules.append((field == "allow", value))
        elif field == "crawl-delay":
            in_agent_block = False
            if current is not None:
                current.delays.append(value)
        elif field == "sitemap":
            if value:
                sitemaps.append(value)
        # Unknown fields are ignored and do not split groups.

    return RobotsRules(groups, sitemaps)
