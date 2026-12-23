"""Adam asmaca oyununun kuralları: kelime doğrulama, tahmin, görünüm ve durum."""

from typing import Set

_HARFLER = frozenset('abcdefghijklmnopqrstuvwxyz')


class Oyun:
    def __init__(self, kelime: str, can: int = 6) -> None:
        if not isinstance(kelime, str) or kelime == '':
            raise ValueError('kelime boş olamaz')
        if any(harf not in _HARFLER for harf in kelime):
            raise ValueError('kelime yalnız a-z küçük harflerinden oluşmalı')
        if not isinstance(can, int) or can < 1:
            raise ValueError('can en az 1 olmalı')
        self._kelime: str = kelime
        self._denenen: Set[str] = set()
        self.can: int = can

    def tahmin(self, harf: str) -> bool:
        if self.durum() != 'sürüyor':
            raise ValueError('oyun bitti, tahmin yapılamaz')
        if not isinstance(harf, str) or len(harf) != 1 or not harf.isascii():
            raise ValueError('tahmin tek bir a-z harfi olmalı')
        kucuk = harf.lower()
        if kucuk not in _HARFLER:
            raise ValueError('tahmin tek bir a-z harfi olmalı')
        if kucuk in self._denenen:
            raise ValueError(f'{kucuk} harfi daha önce denendi')
        self._denenen.add(kucuk)
        if kucuk in self._kelime:
            return True
        self.can -= 1
        return False

    def gorunum(self) -> str:
        return ' '.join(harf if harf in self._denenen else '_' for harf in self._kelime)

    def durum(self) -> str:
        if all(harf in self._denenen for harf in self._kelime):
            return 'kazandı'
        if self.can <= 0:
            return 'kaybetti'
        return 'sürüyor'
