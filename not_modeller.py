from typing import Any

RAKAMLAR = '0123456789'


def sayi_mi(deger: Any) -> bool:
    return isinstance(deger, (int, float)) and not isinstance(deger, bool)


class Degerlendirme:
    def __init__(self, ad: str, agirlik: float) -> None:
        if not isinstance(ad, str) or not ad.strip():
            raise ValueError('Değerlendirme adı boş olmayan bir metin olmalıdır.')
        if not sayi_mi(agirlik) or not 0 < agirlik <= 100:
            raise ValueError('Ağırlık 0 ile 100 arasında (0 hariç) bir sayı olmalıdır.')
        self.ad: str = ad
        self.agirlik: float = agirlik

    def __repr__(self) -> str:
        return f'Degerlendirme(ad={self.ad!r}, agirlik={self.agirlik!r})'


class Ogrenci:
    def __init__(self, numara: str, ad: str) -> None:
        if not isinstance(numara, str) or not (1 <= len(numara) <= 10):
            raise ValueError('Öğrenci numarası 1 ile 10 rakam arasında bir metin olmalıdır.')
        if any(karakter not in RAKAMLAR for karakter in numara):
            raise ValueError('Öğrenci numarası yalnızca rakamlardan oluşmalıdır.')
        if not isinstance(ad, str) or not ad.strip():
            raise ValueError('Öğrenci adı boş olmayan bir metin olmalıdır.')
        self.numara: str = numara
        self.ad: str = ad

    def __repr__(self) -> str:
        return f'Ogrenci(numara={self.numara!r}, ad={self.ad!r})'
