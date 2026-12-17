import re

from person_card import Contact

_ID_RE = re.compile(r"-?[0-9]+")


class ContactRepo:
    """In-memory contact store keyed by id."""

    def __init__(self) -> None:
        self._items: dict[int, Contact] = {}

    def add(self, contact: Contact) -> None:
        if contact.id in self._items:
            raise ValueError(f"id {contact.id} already exists")
        self._items[contact.id] = contact

    def get(self, id: int) -> Contact:
        if id not in self._items:
            raise KeyError(id)
        return self._items[id]

    def update(self, contact: Contact) -> None:
        if contact.id not in self._items:
            raise KeyError(contact.id)
        self._items[contact.id] = contact

    def remove(self, id: int) -> None:
        if id not in self._items:
            raise KeyError(id)
        del self._items[id]

    def all(self) -> list[Contact]:
        return [self._items[key] for key in sorted(self._items)]

    def dump(self) -> str:
        lines = [f"{c.id}|{c.name}|{c.phone}" for c in self.all()]
        return "\n".join(lines)

    @classmethod
    def load(cls, text: str) -> "ContactRepo":
        repo = cls()
        if text == "":
            return repo
        for line in text.split("\n"):
            parts = line.split("|")
            if len(parts) != 3:
                raise ValueError("each line must have exactly 3 fields")
            raw_id, name, phone = parts
            if _ID_RE.fullmatch(raw_id) is None:
                raise ValueError("id must be an integer")
            contact = Contact(int(raw_id), name, phone)
            repo.add(contact)
        return repo
