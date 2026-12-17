import re

_PHONE_RE = re.compile(r"\+?[0-9]{7,15}")
_FORBIDDEN_NAME_CHARS = frozenset("|\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029")


class Contact:
    """A validated contact record: id >= 1, non-blank name, phone with optional '+' and 7-15 digits."""

    def __init__(self, id: int, name: str, phone: str) -> None:
        if isinstance(id, bool) or not isinstance(id, int):
            raise ValueError("id must be an integer")
        if id < 1:
            raise ValueError("id must be at least 1")
        if not isinstance(name, str):
            raise ValueError("name must be a string")
        if name.strip() == "":
            raise ValueError("name must not be blank")
        if any(ch in _FORBIDDEN_NAME_CHARS for ch in name):
            raise ValueError("name contains a forbidden character")
        if not isinstance(phone, str) or _PHONE_RE.fullmatch(phone) is None:
            raise ValueError("phone is invalid")
        self.id = id
        self.name = name
        self.phone = phone

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Contact):
            return NotImplemented
        return (self.id, self.name, self.phone) == (other.id, other.name, other.phone)

    def __hash__(self) -> int:
        return hash((self.id, self.name, self.phone))

    def __repr__(self) -> str:
        return f"Contact(id={self.id!r}, name={self.name!r}, phone={self.phone!r})"
