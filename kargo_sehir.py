from typing import Any, Dict


def _normalize(metin: str) -> str:
    """Şehir adını Türkçe kurallara göre normalize eder.

    Baştaki ve sondaki boşlukları atar, 'İ'yi 'i', 'I'yı 'ı' yapar,
    sonra küçük harfe çevirir.
    """
    temiz = metin.strip().replace('İ', 'i').replace('I', 'ı')
    return temiz.lower()


_SEHIRLER: Dict[str, int] = {
    'İstanbul': 1,
    'Kocaeli': 1,
    'Bursa': 1,
    'Ankara': 2,
    'İzmir': 2,
    'Konya': 2,
    'Eskişehir': 2,
    'Antalya': 3,
    'Erzurum': 3,
    'Van': 3,
    'Diyarbakır': 3,
}

_TABLO: Dict[str, int] = {_normalize(ad): bolge for ad, bolge in _SEHIRLER.items()}


def bolge_bul(sehir: Any) -> int:
    """Şehir adından bölge numarasını (1, 2 ya da 3) döndürür.

    Bilinmeyen şehir ya da metin olmayan girdi için KeyError fırlatır.
    """
    if not isinstance(sehir, str):
        raise KeyError(sehir)
    anahtar = _normalize(sehir)
    if anahtar not in _TABLO:
        raise KeyError(sehir)
    return _TABLO[anahtar]
