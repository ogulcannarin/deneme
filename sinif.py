import math
from typing import Any

from not_hesap import (
    agirlik_toplami_tam_mi,
    agirlikli_ortalama,
    degerlendirmeleri_normalize,
    harf_notu,
    puan_dogrula,
)
from not_hesap import ham_ortalama as _ham_ortalama
from not_modeller import Degerlendirme, Ogrenci

FINAL_AD: str = 'final'


class Sinif:
    """Bir dersin değerlendirmelerini, öğrencilerini ve notlarını yönetir."""

    def __init__(self, degerlendirmeler: Any) -> None:
        """Değerlendirme listesini doğrular; ağırlık toplamı 100 ve adlar benzersiz olmalıdır."""
        liste = degerlendirmeleri_normalize(degerlendirmeler)
        adlar: set[str] = set()
        for degerlendirme in liste:
            if degerlendirme.ad in adlar:
                raise ValueError(f'Aynı adlı değerlendirme birden fazla tanımlanmış: {degerlendirme.ad}')
            adlar.add(degerlendirme.ad)
        if not agirlik_toplami_tam_mi(liste):
            raise ValueError('Değerlendirme ağırlıklarının toplamı 100 olmalıdır.')
        self._degerlendirmeler: dict[str, Degerlendirme] = {d.ad: d for d in liste}
        self._ogrenciler: dict[str, Ogrenci] = {}
        self._notlar: dict[str, dict[str, Any]] = {}

    def _degerlendirme_listesi(self) -> list[Degerlendirme]:
        """Tanımlı değerlendirmelerin listesini döndürür."""
        return list(self._degerlendirmeler.values())

    def _ogrenci_kontrol(self, numara: str) -> None:
        """Öğrenci kayıtlı değilse KeyError fırlatır."""
        if numara not in self._ogrenciler:
            raise KeyError(numara)

    def _harf_hesapla(self, numara: str, ortalama_degeri: float) -> str:
        """Gösterilen (2 ondalığa yuvarlanmış) ortalamadan harf notunu hesaplar."""
        if FINAL_AD in self._degerlendirmeler:
            final = self._notlar[numara].get(FINAL_AD)
            if final is None:
                final = 0
            return harf_notu(ortalama_degeri, final)
        return harf_notu(ortalama_degeri)

    def ogrenci_ekle(self, ogrenci: Ogrenci) -> None:
        """Yeni bir öğrenci ekler; aynı numara ikinci kez eklenemez."""
        if not isinstance(ogrenci, Ogrenci):
            raise ValueError('Yalnızca Ogrenci nesnesi eklenebilir.')
        if ogrenci.numara in self._ogrenciler:
            raise ValueError(f'Bu numara zaten kayıtlı: {ogrenci.numara}')
        self._ogrenciler[ogrenci.numara] = ogrenci
        self._notlar[ogrenci.numara] = {}

    def not_gir(self, numara: str, degerlendirme_adi: str, puan: Any) -> None:
        """Öğrencinin bir değerlendirmesine puan girer; hata durumunda mevcut durum değişmez."""
        self._ogrenci_kontrol(numara)
        if degerlendirme_adi not in self._degerlendirmeler:
            raise KeyError(degerlendirme_adi)
        puan_dogrula(puan)
        self._notlar[numara][degerlendirme_adi] = puan

    def ham_ortalama(self, numara: str) -> float:
        """Yuvarlanmamış ağırlıklı ortalamayı döndürür (sınıf ortalaması için)."""
        self._ogrenci_kontrol(numara)
        return _ham_ortalama(self._notlar[numara], self._degerlendirme_listesi())

    def ortalama(self, numara: str) -> float:
        """2 ondalığa yuvarlanmış ağırlıklı ortalamayı döndürür."""
        self._ogrenci_kontrol(numara)
        return agirlikli_ortalama(self._notlar[numara], self._degerlendirme_listesi())

    def harf(self, numara: str) -> str:
        """Gösterilen ortalamaya göre harf notunu döndürür."""
        ortalama_degeri = self.ortalama(numara)
        return self._harf_hesapla(numara, ortalama_degeri)

    def siralama(self) -> list[tuple[str, str, float, str]]:
        """Öğrencileri gösterilen ortalamaya göre azalan, eşitlikte numaraya göre artan sıralar."""
        kayitlar: list[tuple[float, int, str, str, str]] = []
        for numara, ogrenci in self._ogrenciler.items():
            ort = self.ortalama(numara)
            harf_degeri = self._harf_hesapla(numara, ort)
            kayitlar.append((ort, int(numara), numara, ogrenci.ad, harf_degeri))
        kayitlar.sort(key=lambda kayit: (-kayit[0], kayit[1]))
        return [(numara, ad, ort, harf_degeri) for ort, _, numara, ad, harf_degeri in kayitlar]

    def istatistik(self, degerlendirme_adi: str) -> dict[str, float]:
        """Girilmiş puanların en yüksek, en düşük ve ortalamasını döndürür."""
        if degerlendirme_adi not in self._degerlendirmeler:
            raise KeyError(degerlendirme_adi)
        puanlar = [
            notlar[degerlendirme_adi]
            for notlar in self._notlar.values()
            if notlar.get(degerlendirme_adi) is not None
        ]
        if not puanlar:
            raise ValueError(f'Bu değerlendirmeye hiç puan girilmemiş: {degerlendirme_adi}')
        return {
            'en_yuksek': max(puanlar),
            'en_dusuk': min(puanlar),
            'ortalama': round(math.fsum(puanlar) / len(puanlar), 2),
        }
