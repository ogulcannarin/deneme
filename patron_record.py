from dataclasses import dataclass

_LINE_BREAKS = frozenset(chr(code) for code in (10, 11, 12, 13, 28, 29, 30, 133, 8232, 8233))
_DIGITS = '0123456789'


@dataclass(eq=True)
class Contact:
    id: int
    name: str
    phone: str

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or isinstance(self.id, bool) or self.id < 1:
            raise ValueError('id must be an integer >= 1')
        if not isinstance(self.name, str) or self.name.strip() == '':
            raise ValueError('name must not be blank')
        if '|' in self.name or any(ch in _LINE_BREAKS for ch in self.name):
            raise ValueError("name must not contain '|' or line breaks")
        if not isinstance(self.phone, str):
            raise ValueError('phone must be a string')
        digits = self.phone[1:] if self.phone.startswith('+') else self.phone
        if not 7 <= len(digits) <= 15 or any(ch not in _DIGITS for ch in digits):
            raise ValueError("phone must be an optional '+' followed by 7-15 digits")
