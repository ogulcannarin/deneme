import re
from dataclasses import dataclass

_TUTAR_RE = re.compile(r'([0-9]+)(?:[.,]([0-9]{2}))?')
_TAM_SAYI_RE = re.compile(r'[0-9]+')


def tutari_coz(metin: str) -> int:
    # '12.50', '12,50' veya '12' (lira) biçimini tam sayı kuruşa çevirir.
    if not isinstance(metin, str):
        raise ValueError('tutar metin olmalı')
    eslesme = _TUTAR_RE.fullmatch(metin.strip())
    if eslesme is None:
        raise ValueError(f'geçersiz tutar: {metin}')
    lira = int(eslesme.group(1))
    kurus = int(eslesme.group(2) or 0)
    return lira * 100 + kurus


def kurus_metni(tutar: int) -> str:
    if tutar < 0:
        return '-' + kurus_metni(-tutar)
    return f'{tutar // 100}.{tutar % 100:02d}'


def _tam_sayi(deger: object, alan: str) -> int:
    if isinstance(deger, bool) or not isinstance(deger, int):
        raise ValueError(f'{alan} tam sayı olmalı')
    return deger


def _ad_coz(ad: object) -> tuple[str, str]:
    if not isinstance(ad, str):
        raise ValueError('ürün adı metin olmalı')
    temiz = ' '.join(ad.split())
    if not temiz:
        raise ValueError('ürün adı boş olamaz')
    return temiz, temiz.casefold()


@dataclass
class _Satir:
    ad: str
    birim_kurus: int
    adet: int


class Fis:
    def __init__(self) -> None:
        self._satirlar: dict[str, _Satir] = {}
        self._yuzde = 0

    def ekle(self, ad: str, birim_kurus: int, adet: int = 1) -> tuple[str, int, int]:
        temiz, anahtar = _ad_coz(ad)
        birim = _tam_sayi(birim_kurus, 'birim fiyat')
        miktar = _tam_sayi(adet, 'adet')
        if birim <= 0:
            raise ValueError('birim fiyat pozitif olmalı')
        if miktar <= 0:
            raise ValueError('adet pozitif olmalı')
        mevcut = self._satirlar.get(anahtar)
        if mevcut is None:
            mevcut = _Satir(temiz, birim, miktar)
            self._satirlar[anahtar] = mevcut
        else:
            if mevcut.birim_kurus != birim:
                raise ValueError(f'{mevcut.ad} farklı fiyatla eklenemez')
            mevcut.adet += miktar
        return mevcut.ad, mevcut.adet, mevcut.birim_kurus * mevcut.adet

    def cikar(self, ad: str) -> str:
        if not isinstance(ad, str):
            raise KeyError(ad)
        anahtar = ' '.join(ad.split()).casefold()
        satir = self._satirlar.pop(anahtar, None)
        if satir is None:
            raise KeyError(f'ürün fişte yok: {ad}')
        return satir.ad

    def indirim(self, yuzde: int) -> None:
        oran = _tam_sayi(yuzde, 'indirim yüzdesi')
        if not 0 <= oran <= 100:
            raise ValueError('indirim yüzdesi 0-100 arası olmalı')
        self._yuzde = oran

    @property
    def yuzde(self) -> int:
        return self._yuzde

    def satirlar(self) -> list[tuple[str, int, int]]:
        return [(s.ad, s.adet, s.birim_kurus * s.adet) for s in self._satirlar.values()]

    def ara_toplam(self) -> int:
        return sum(tutar for _, _, tutar in self.satirlar())

    def indirim_tutari(self) -> int:
        return self.ara_toplam() * self._yuzde // 100

    def toplam(self) -> int:
        return self.ara_toplam() - self.indirim_tutari()
