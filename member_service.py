from member_record import Member
from member_repo import MemberRepo


class MemberService:
    """Application-level operations on top of a MemberRepo."""

    def __init__(self, repo: MemberRepo) -> None:
        self.repo = repo

    def register(self, name: str, phone: str) -> Member:
        members = self.repo.all()
        next_id = max((m.id for m in members), default=0) + 1
        member = Member(next_id, name, phone)
        if any(m.phone == phone for m in members):
            raise ValueError("phone is already registered")
        self.repo.add(member)
        return member

    def rename(self, id: int, name: str) -> Member:
        current = self.repo.get(id)
        updated = Member(id, name, current.phone)
        self.repo.update(updated)
        return updated

    def search(self, prefix: str) -> list[Member]:
        folded_prefix = prefix.casefold()
        matches = [m for m in self.repo.all() if m.name.casefold().startswith(folded_prefix)]
        return sorted(matches, key=lambda m: (m.name.casefold(), m.id))

    def export(self) -> str:
        return self.repo.dump()

    def import_text(self, text: str) -> None:
        loaded = MemberRepo.load(text)
        self.repo.replace_all(loaded.all())
