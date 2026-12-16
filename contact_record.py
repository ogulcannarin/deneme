from dataclasses import dataclass
import re

_PHONE_PATTERN = re.compile(r'[+]?[0-9]{7,15}')


def validate_name(name: str) -> None:
    if not isinstance(name, str):
        raise ValueError('name must be a string')
    if name.strip() == '':
        raise ValueError('name must not be blank')
    if '|' in name or '\n' in name or '\r' in name:
        raise ValueError('name must not contain pipe or line break characters')


def validate_phone(phone: str) -> None:
    if not isinstance(phone, str) or _PHONE_PATTERN.fullmatch(phone) is None:
        raise ValueError('phone must be an optional leading plus followed by 7 to 15 digits')


@dataclass(init=False, eq=True)
class Contact:
    id: int
    name: str
    phone: str

    def __init__(self, id: int, name: str, phone: str) -> None:
        if isinstance(id, bool) or not isinstance(id, int) or id < 1:
            raise ValueError('id must be an integer greater than or equal to 1')
        validate_name(name)
        validate_phone(phone)
        self.id = id
        self.name = name
        self.phone = phone
