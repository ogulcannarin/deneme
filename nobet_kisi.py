from datetime import date
from typing import Iterable


class Kisi:
    def __init__(self, ad: str, izinler: Iterable[date] = ()) -> None:
        if not isinstance(ad, str) or not ad.strip():
            raise ValueError('ad boş ya da yalnız boşluklardan oluşamaz')
        self.ad: str = ad
        self.izinler: tuple[date, ...] = tuple(sorted(set(izinler)))

    def musait(self, gun: date) -> bool:
        return gun not in self.izinler
