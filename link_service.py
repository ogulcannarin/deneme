from typing import Optional

_ALLOWED_CODE_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")
_URL_PREFIXES = ("http://", "https://")


class LinkExhausted(Exception):
    """Raised when a limited link has no remaining hits."""


def _is_valid_code(code: str) -> bool:
    if not 3 <= len(code) <= 12:
        return False
    return all(char in _ALLOWED_CODE_CHARS for char in code)


def _validate_max_hits(max_hits: object) -> int:
    if isinstance(max_hits, bool) or not isinstance(max_hits, int) or max_hits < 1:
        raise ValueError("max_hits must be a positive integer")
    return max_hits


class LinkService:
    """In-memory URL shortener store."""

    def __init__(self) -> None:
        self._urls: dict[str, str] = {}
        self._hits: dict[str, int] = {}
        self._limits: dict[str, int] = {}

    def shorten(
        self,
        url: str,
        code: Optional[str] = None,
        max_hits: Optional[int] = None,
    ) -> str:
        if not isinstance(url, str) or not url.startswith(_URL_PREFIXES):
            raise ValueError("url must start with http:// or https://")
        limit: Optional[int] = None
        if max_hits is not None:
            limit = _validate_max_hits(max_hits)
        if code is None:
            chosen = self._next_auto_code()
        else:
            if not isinstance(code, str) or not _is_valid_code(code):
                raise ValueError("code must be 3-12 characters of lowercase letters and digits")
            if code in self._urls:
                raise ValueError("code is already in use")
            chosen = code
        self._urls[chosen] = url
        self._hits[chosen] = 0
        if limit is None:
            self._limits.pop(chosen, None)
        else:
            self._limits[chosen] = limit
        return chosen

    def _next_auto_code(self) -> str:
        number = 1
        while "lnk" + str(number) in self._urls:
            number += 1
        return "lnk" + str(number)

    def get_url(self, code: str) -> str:
        """Return the URL for a code without changing the hit count."""
        if not isinstance(code, str) or code not in self._urls:
            raise KeyError(code)
        return self._urls[code]

    def resolve(self, code: str) -> str:
        """Return the URL and count a hit; limited links raise LinkExhausted when used up."""
        url = self.get_url(code)
        limit = self._limits.get(code)
        if limit is not None and self._hits[code] >= limit:
            raise LinkExhausted("link has no remaining hits")
        self._hits[code] += 1
        return url

    def remaining(self, code: str) -> Optional[int]:
        """Return the remaining hit allowance, or None for an unlimited link."""
        if not isinstance(code, str) or code not in self._urls:
            raise KeyError(code)
        limit = self._limits.get(code)
        if limit is None:
            return None
        return max(limit - self._hits[code], 0)

    def hits(self, code: str) -> int:
        if not isinstance(code, str) or code not in self._hits:
            raise KeyError(code)
        return self._hits[code]

    def delete(self, code: str) -> None:
        if not isinstance(code, str) or code not in self._urls:
            raise KeyError(code)
        del self._urls[code]
        del self._hits[code]
        self._limits.pop(code, None)

    def update_url(self, code: str, url: str) -> None:
        """Point an existing code to a new URL; hits are left unchanged."""
        if not isinstance(code, str) or code not in self._urls:
            raise KeyError(code)
        if not isinstance(url, str) or not url.startswith(_URL_PREFIXES):
            raise ValueError("url must start with http:// or https://")
        self._urls[code] = url

    def reset_hits(self, code: str) -> int:
        """Set the hit count of a code to 0 and return the previous count."""
        if not isinstance(code, str) or code not in self._hits:
            raise KeyError(code)
        previous = self._hits[code]
        self._hits[code] = 0
        return previous

    def top(self, n: int) -> list[tuple[str, int]]:
        """Return up to n (code, hits) pairs, most hits first, ties by code."""
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError("n must be a positive integer")
        ranked = sorted(self._hits.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:n]
