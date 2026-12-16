from typing import List

from contact_record import Contact, validate_name
from contact_repo import ContactRepo


class ContactService:
    def __init__(self, repo: ContactRepo) -> None:
        self.repo = repo

    def register(self, name: str, phone: str) -> Contact:
        existing = self.repo.all()
        next_id = max((contact.id for contact in existing), default=0) + 1
        contact = Contact(next_id, name, phone)
        if any(item.phone == phone for item in existing):
            raise ValueError('a contact with this phone already exists')
        self.repo.add(contact)
        return contact

    def rename(self, id: int, name: str) -> Contact:
        validate_name(name)
        current = self.repo.get(id)
        updated = Contact(current.id, name, current.phone)
        self.repo.update(updated)
        return updated

    def search(self, prefix: str) -> List[Contact]:
        folded_prefix = prefix.casefold()
        matches = [
            contact for contact in self.repo.all()
            if contact.name.casefold().startswith(folded_prefix)
        ]
        matches.sort(key=lambda contact: (contact.name.casefold(), contact.id))
        return matches

    def export(self) -> str:
        return self.repo.dump()

    def import_text(self, text: str) -> None:
        parsed = ContactRepo.load(text)
        records = parsed.all()
        self.repo.clear()
        for contact in records:
            self.repo.add(contact)
