import re

from member_record import Member

_ID_PATTERN = re.compile(r"-?[0-9]+")


class MemberRepo:
    """In-memory member store keyed by id."""

    def __init__(self) -> None:
        self._members: dict = {}

    def add(self, member: Member) -> None:
        if member.id in self._members:
            raise ValueError(f"member with id {member.id} already exists")
        self._members[member.id] = member

    def get(self, id: int) -> Member:
        if id not in self._members:
            raise KeyError(id)
        return self._members[id]

    def update(self, member: Member) -> None:
        if member.id not in self._members:
            raise KeyError(member.id)
        self._members[member.id] = member

    def remove(self, id: int) -> None:
        if id not in self._members:
            raise KeyError(id)
        del self._members[id]

    def all(self) -> list[Member]:
        return [self._members[key] for key in sorted(self._members)]

    def replace_all(self, members: list[Member]) -> None:
        """Replace every stored member; raises ValueError on duplicate ids and leaves the repo unchanged."""
        new_members: dict = {}
        for member in members:
            if member.id in new_members:
                raise ValueError(f"duplicate id {member.id}")
            new_members[member.id] = member
        self._members = new_members

    def dump(self) -> str:
        return "\n".join(f"{m.id}|{m.name}|{m.phone}" for m in self.all())

    @classmethod
    def load(cls, text: str) -> "MemberRepo":
        if not isinstance(text, str):
            raise ValueError("text must be a string")
        repo = cls()
        if text == "":
            return repo
        for line in text.split("\n"):
            fields = line.split("|")
            if len(fields) != 3:
                raise ValueError("each line must have exactly 3 pipe-separated fields")
            raw_id, name, phone = fields
            if _ID_PATTERN.fullmatch(raw_id) is None:
                raise ValueError("id must be an integer")
            member = Member(int(raw_id), name, phone)
            if member.id in repo._members:
                raise ValueError(f"duplicate id {member.id}")
            repo._members[member.id] = member
        return repo
