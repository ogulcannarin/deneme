"""In-memory packing list that keeps insertion order and packed flags."""


class UnknownItemError(ValueError):
    """Raised when an operation refers to an item that is not on the list."""


class PackingList:
    """A packing list whose items keep their insertion order."""

    def __init__(self) -> None:
        self._packed: dict[str, bool] = {}

    @staticmethod
    def _normalize(name: str) -> str:
        if not isinstance(name, str):
            raise TypeError('Öğe adı metin olmalıdır.')
        cleaned = name.strip()
        if not cleaned:
            raise ValueError('Öğe adı boş olamaz.')
        return cleaned

    def add(self, name: str) -> None:
        key = self._normalize(name)
        if key in self._packed:
            raise ValueError(f'\'{key}\' zaten listede.')
        self._packed[key] = False

    def pack(self, name: str) -> None:
        key = self._normalize(name)
        if key not in self._packed:
            raise UnknownItemError(f'\'{key}\' listede bulunamadı.')
        self._packed[key] = True

    def missing(self) -> list[str]:
        return [item for item, packed in self._packed.items() if not packed]

    def entries(self) -> list[tuple[str, bool]]:
        return list(self._packed.items())
