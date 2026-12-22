from typing import Any

_TURK_ALFABESI = 'abcçdefgğhıijklmnoöprsştuüvyz'
_ALFABE_SIRASI = {harf: indeks for indeks, harf in enumerate(_TURK_ALFABESI)}


def _turkce_kucuk(metin: str) -> str:
    # I -> ı ve İ -> i dönüşümü Python'un varsayılan küçük harf dönüşümünden önce yapılır.
    return metin.replace('I', 'ı').replace('İ', 'i').lower()


def _normalize(metin: str) -> str:
    return ' '.join(_turkce_kucuk(metin).split())


def yeni_kutu(kutu: object, dogru: object) -> int:
    if isinstance(kutu, bool) or not isinstance(kutu, int):
        raise ValueError('kutu tam sayı olmalıdır')
    if kutu < 1 or kutu > 5:
        raise ValueError('kutu 1-5 aralığında olmalıdır')
    if dogru:
        return min(kutu + 1, 5)
    return 1


def dogru_mu(cevap: object, anlam: object) -> bool:
    if not isinstance(cevap, str) or not isinstance(anlam, str):
        return False
    aday = _normalize(cevap)
    if not aday:
        return False
    for parca in anlam.split(','):
        if _normalize(parca) == aday:
            return True
    return False


def sira_anahtari(metin: str) -> tuple[tuple[int, int], ...]:
    kucuk = _turkce_kucuk(metin)
    return tuple(
        (_ALFABE_SIRASI.get(harf, len(_TURK_ALFABESI)), ord(harf)) for harf in kucuk
    )
