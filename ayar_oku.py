from typing import Mapping


class HataliSatir(ValueError):
    """Ayar metninde geçersiz bir satır bulunduğunda fırlatılır."""

    def __init__(self, satir: int, mesaj: str = "") -> None:
        if not mesaj:
            mesaj = f"hatalı satır {satir}"
        super().__init__(mesaj)
        self.satir = satir


def oku(metin: str) -> dict[str, str]:
    """Ayar metnini {ad: değer} sözlüğüne çevirir."""
    sonuc: dict[str, str] = {}
    for numara, ham in enumerate(metin.splitlines(), start=1):
        satir = ham.strip()
        if not satir or satir.startswith("#"):
            continue
        if "=" not in satir:
            raise HataliSatir(numara)
        ad, _, deger = satir.partition("=")
        ad = ad.strip()
        deger = deger.strip()
        if not ad:
            raise HataliSatir(numara)
        if ad in sonuc:
            raise HataliSatir(numara)
        sonuc[ad] = deger
    return sonuc


def karsilastir(
    eski: Mapping[str, str], yeni: Mapping[str, str]
) -> dict[str, list[str]]:
    """İki ayar sözlüğünü eklenen, silinen ve değişen adlara göre karşılaştırır."""
    eklenen = sorted(ad for ad in yeni if ad not in eski)
    silinen = sorted(ad for ad in eski if ad not in yeni)
    degisen = sorted(
        ad for ad in eski if ad in yeni and eski[ad] != yeni[ad]
    )
    return {"eklenen": eklenen, "silinen": silinen, "degisen": degisen}
