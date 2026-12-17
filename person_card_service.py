from person_card import Contact
from person_card_repo import ContactRepo


class ContactService:
    """Registration, renaming, search and text import/export over a ContactRepo."""

    def __init__(self, repo: ContactRepo) -> None:
        self.repo = repo

    def register(self, name: str, phone: str) -> Contact:
        existing = self.repo.all()
        new_id = max((c.id for c in existing), default=0) + 1
        contact = Contact(new_id, name, phone)
        if any(c.phone == phone for c in existing):
            raise ValueError("phone is already registered")
        self.repo.add(contact)
        return contact

    def rename(self, id: int, name: str) -> Contact:
        current = self.repo.get(id)
        updated = Contact(id, name, current.phone)
        self.repo.update(updated)
        return updated

    def search(self, prefix: str) -> list[Contact]:
        folded_prefix = prefix.casefold()
        matches = [c for c in self.repo.all() if c.name.casefold().startswith(folded_prefix)]
        return sorted(matches, key=lambda c: (c.name.casefold(), c.id))

    def export(self) -> str:
        return self.repo.dump()

    def import_text(self, text: str) -> None:
        parsed = ContactRepo.load(text)
        for contact in self.repo.all():
            self.repo.remove(contact.id)
        for contact in parsed.all():
            self.repo.add(contact)
