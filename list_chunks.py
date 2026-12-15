"""Liste parçalama yardımcıları: sabit boyutlu parçalar ve kayan pencereler."""


def chunks(items: list, size: int) -> list[list]:
    if size < 1:
        raise ValueError("size 1 veya daha büyük olmalı")
    return [list(items[start:start + size]) for start in range(0, len(items), size)]


def windows(items: list, size: int) -> list[list]:
    if size < 1:
        raise ValueError("size 1 veya daha büyük olmalı")
    return [list(items[start:start + size]) for start in range(len(items) - size + 1)]
