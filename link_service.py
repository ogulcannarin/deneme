from typing import Optional

_ALLOWED_CODE_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")
_URL_PREFIXES = ("http://", "https://")


def _is_valid_code(code: str) -> bool:
    if not 3 <= len(code) <= 12:
        return False
    return all(char in _ALLOWED_CODE_CHARS for char in code)


class LinkService:
    """In-memory URL shortener store."""

    def __init__(self) -> None:
        self._urls: dict[str, str] = {}
        self._hits: dict[str, int] = {}

    def shorten(self, url: str, code: Optional[str] = None) -> str:
        if not isinstance(url, str) or not url.startswith(_URL_PREFIXES):
            raise ValueError("url must start with http:// or https://")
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
        url = self.get_url(code)
        self._hits[code] += 1
        return url

    def hits(self, code: str) -> int:
        if not isinstance(code, str) or code not in self._hits:
            raise KeyError(code)
        return self._hits[code]

    def delete(self, code: str) -> None:
        if not isinstance(code, str) or code not in self._urls:
            raise KeyError(code)
        del self._urls[code]
        del self._hits[code]
