from patron_record import Contact

_DIGITS = '0123456789'


class ContactRepo:
    def __init__(self) -> None:
        self._contacts: dict[int, Contact] = {}

    def add(self, contact: Contact) -> None:
        if contact.id in self._contacts:
            raise ValueError(f'contact id {contact.id} already exists')
        self._contacts[contact.id] = contact

    def get(self, id: int) -> Contact:
        if id not in self._contacts:
            raise KeyError(id)
        return self._contacts[id]

    def update(self, contact: Contact) -> None:
        if contact.id not in self._contacts:
            raise KeyError(contact.id)
        self._contacts[contact.id] = contact

    def remove(self, id: int) -> None:
        if id not in self._contacts:
            raise KeyError(id)
        self._contacts.pop(id)

    def all(self) -> list[Contact]:
        return [self._contacts[key] for key in sorted(self._contacts)]

    def dump(self) -> str:
        return '\n'.join(f'{c.id}|{c.name}|{c.phone}' for c in self.all())

    @classmethod
    def load(cls, text: str) -> 'ContactRepo':
        repo = cls()
        if text == '':
            return repo
        for line in text.split('\n'):
            parts = line.split('|')
            if len(parts) != 3:
                raise ValueError(f'line must have 3 fields: {line!r}')
            raw_id, name, phone = parts
            if raw_id == '' or any(ch not in _DIGITS for ch in raw_id):
                raise ValueError(f'id must be an integer: {raw_id!r}')
            repo.add(Contact(int(raw_id), name, phone))
        return repo

    def replace_with(self, other: 'ContactRepo') -> None:
        self._contacts = dict(other._contacts)
