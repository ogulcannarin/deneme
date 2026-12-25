'''Izgarada yön bazlı kelime arama.'''

from avi_izgara import Izgara

YONLER: dict[str, tuple[int, int]] = {
    'D': (0, 1),
    'B': (0, -1),
    'G': (1, 0),
    'K': (-1, 0),
    'GD': (1, 1),
    'GB': (1, -1),
    'KD': (-1, 1),
    'KB': (-1, -1),
}

YON_SIRASI: tuple[str, ...] = ('D', 'B', 'G', 'K', 'GD', 'GB', 'KD', 'KB')


def _eslesir(izgara: Izgara, kelime: str, satir: int, sutun: int, dr: int, dc: int) -> bool:
    for i, harf in enumerate(kelime):
        r = satir + i * dr
        c = sutun + i * dc
        if not izgara.icinde(r, c) or izgara.harf(r, c) != harf:
            return False
    return True


def bul(izgara: Izgara, kelime: str) -> list[tuple[int, int, str]]:
    '''Kelimenin geçtiği (satir, sutun, yon) demetlerini satır, sütun, yön sırasıyla döndürür.'''
    if not isinstance(kelime, str) or kelime == '':
        raise ValueError('kelime boş olmayan bir metin olmalıdır')
    yonler = ('D',) if len(kelime) == 1 else YON_SIRASI
    sonuc: list[tuple[int, int, str]] = []
    for satir in range(izgara.satir_sayisi):
        for sutun in range(izgara.sutun_sayisi):
            if izgara.harf(satir, sutun) != kelime[0]:
                continue
            for yon in yonler:
                dr, dc = YONLER[yon]
                if _eslesir(izgara, kelime, satir, sutun, dr, dc):
                    sonuc.append((satir, sutun, yon))
    return sonuc
