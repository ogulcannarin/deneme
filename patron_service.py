from patron_record import Contact
from patron_repo import ContactRepo


class ContactService:
    def __init__(self, repo: ContactRepo) -> None:
        self.repo = repo

    def register(self, name: str, phone: str) -> Contact:
        existing = self.repo.all()
        for contact in existing:
            if contact.phone == phone:
                raise ValueError(f'phone {phone} is already registered')
        next_id = existing[-1].id + 1 if existing else 1
        contact = Contact(next_id, name, phone)
        self.repo.add(contact)
        return contact

    def rename(self, id: int, name: str) -> Contact:
        current = self.repo.get(id)
        updated = Contact(current.id, name, current.phone)
        self.repo.update(updated)
        return updated

    def search(self, prefix: str) -> list[Contact]:
        folded = prefix.casefold()
        matches = [c for c in self.repo.all() if c.name.casefold().startswith(folded)]
        return sorted(matches, key=lambda c: (c.name, c.id))

    def export(self) -> str:
        return self.repo.dump()

    def import_text(self, text: str) -> None:
        parsed = ContactRepo.load(text)
        self.repo.replace_with(parsed)
