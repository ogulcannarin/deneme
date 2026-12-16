import re

_PHONE_PATTERN = re.compile(r"\+?[0-9]{7,15}")
_FORBIDDEN_NAME_CHARS = ("|", "\n", "\r")


class Member:
    """Contact record with validated id, name and phone."""

    __slots__ = ("id", "name", "phone")

    def __init__(self, id: int, name: str, phone: str) -> None:
        if isinstance(id, bool) or not isinstance(id, int) or id < 1:
            raise ValueError("id must be an integer >= 1")
        if not isinstance(name, str):
            raise ValueError("name must be a string")
        if not name.strip():
            raise ValueError("name must not be blank")
        for ch in _FORBIDDEN_NAME_CHARS:
            if ch in name:
                raise ValueError("name must not contain '|', newline or carriage return")
        if not isinstance(phone, str) or _PHONE_PATTERN.fullmatch(phone) is None:
            raise ValueError("phone must be an optional leading '+' followed by 7-15 digits")
        self.id = id
        self.name = name
        self.phone = phone

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Member):
            return NotImplemented
        return (self.id, self.name, self.phone) == (other.id, other.name, other.phone)

    def __hash__(self) -> int:
        return hash((self.id, self.name, self.phone))

    def __repr__(self) -> str:
        return f"Member(id={self.id!r}, name={self.name!r}, phone={self.phone!r})"
