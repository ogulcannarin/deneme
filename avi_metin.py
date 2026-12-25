'''Bulmaca çözümü ve kullanılmayan harflerin metin çıktıları.'''

from typing import Iterable

from avi_ara import YONLER, bul
from avi_izgara import Izgara


def _kullanilan_hucreler(izgara: Izgara, kelimeler: Iterable[str]) -> set[tuple[int, int]]:
    kullanilan: set[tuple[int, int]] = set()
    for kelime in kelimeler:
        for satir, sutun, yon in bul(izgara, kelime):
            dr, dc = YONLER[yon]
            for i in range(len(kelime)):
                kullanilan.add((satir + i * dr, sutun + i * dc))
    return kullanilan


def coz(izgara: Izgara, kelimeler: Iterable[str]) -> str:
    '''Kelime hücrelerini koruyup diğer hücreleri '.' yapan metni döndürür.'''
    kullanilan = _kullanilan_hucreler(izgara, kelimeler)
    satirlar: list[str] = []
    for satir in range(izgara.satir_sayisi):
        hucreler = [
            izgara.harf(satir, sutun) if (satir, sutun) in kullanilan else '.'
            for sutun in range(izgara.sutun_sayisi)
        ]
        satirlar.append(''.join(hucreler))
    return '\n'.join(satirlar)


def kalan(izgara: Izgara, kelimeler: Iterable[str]) -> str:
    '''Hiçbir kelimede kullanılmayan harfleri soldan sağa, yukarıdan aşağıya birleştirir.'''
    kullanilan = _kullanilan_hucreler(izgara, kelimeler)
    harfler: list[str] = []
    for satir in range(izgara.satir_sayisi):
        for sutun in range(izgara.sutun_sayisi):
            if (satir, sutun) not in kullanilan:
                harfler.append(izgara.harf(satir, sutun))
    return ''.join(harfler)
