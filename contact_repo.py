from typing import List

from contact_record import Contact


def _is_ascii_digits(text: str) -> bool:
    return text != '' and all('0' <= ch <= '9' for ch in text)


class ContactRepo:
    def __init__(self) -> None:
        self._items: dict = {}

    def add(self, contact: Contact) -> None:
        if contact.id in self._items:
            raise ValueError('a contact with this id already exists')
        self._items[contact.id] = contact

    def get(self, id: int) -> Contact:
        if id not in self._items:
            raise KeyError(id)
        return self._items[id]

    def update(self, contact: Contact) -> None:
        if contact.id not in self._items:
            raise KeyError(contact.id)
        self._items[contact.id] = contact

    def delete(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def clear(self) -> None:
        self._items.clear()

    def all(self) -> List[Contact]:
        return [self._items[key] for key in sorted(self._items)]

    def dump(self) -> str:
        return '\n'.join(
            f'{contact.id}|{contact.name}|{contact.phone}' for contact in self.all()
        )

    @classmethod
    def load(cls, text: str) -> 'ContactRepo':
        if not isinstance(text, str):
            raise ValueError('text must be a string')
        repo = cls()
        if text == '':
            return repo
        for line in text.split('\n'):
            parts = line.split('|')
            if len(parts) != 3:
                raise ValueError('each record line must have exactly 3 fields')
            raw_id, name, phone = parts
            if not _is_ascii_digits(raw_id):
                raise ValueError('record id must be an integer')
            repo.add(Contact(int(raw_id), name, phone))
        return repo
