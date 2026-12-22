"""Grupla sonucunu sabit genişlikli metin tabloya çevirir."""

from typing import Any

_AYIRICI = "  "


def _ciro_metni(kurus: int) -> str:
    lira, kalan = divmod(kurus, 100)
    return f"{lira}.{kalan:02d}"


def tablo(satirlar: list[tuple[Any, int, int]], baslik: str) -> str:
    """(anahtar, adet, ciro_kurus) satırlarından metin tablo üretir."""
    sol: list[str] = [str(baslik)]
    orta: list[str] = ["Adet"]
    sag: list[str] = ["Ciro"]
    toplam_adet = 0
    toplam_ciro = 0
    for anahtar, adet, ciro in satirlar:
        sol.append(str(anahtar))
        orta.append(str(adet))
        sag.append(_ciro_metni(ciro))
        toplam_adet += adet
        toplam_ciro += ciro
    sol.append("Toplam")
    orta.append(str(toplam_adet))
    sag.append(_ciro_metni(toplam_ciro))

    genislik_sol = max(len(metin) for metin in sol)
    genislik_orta = max(len(metin) for metin in orta)
    genislik_sag = max(len(metin) for metin in sag)

    def satir_olustur(a: str, b: str, c: str) -> str:
        return (
            a.ljust(genislik_sol) + _AYIRICI + b.rjust(genislik_orta) + _AYIRICI + c.rjust(genislik_sag)
        ).rstrip()

    cizgi = _AYIRICI.join(
        ["-" * genislik_sol, "-" * genislik_orta, "-" * genislik_sag]
    )
    satir_listesi = [satir_olustur(sol[0], orta[0], sag[0]), cizgi]
    for indeks in range(1, len(sol)):
        satir_listesi.append(satir_olustur(sol[indeks], orta[indeks], sag[indeks]))
    return "\n".join(satir_listesi)
