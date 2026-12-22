from typing import Any, Optional

from lig_mac import mac_coz
from lig_takim import Takim


class Lig:
    def __init__(self) -> None:
        self._takimlar: dict[str, Takim] = {}
        self._oynanan_eslesmeler: set[tuple[str, str]] = set()

    def takim_ekle(self, ad: str) -> None:
        yeni: Takim = Takim(ad)
        if yeni.ad in self._takimlar:
            raise ValueError("Bu adda bir takım zaten var: " + yeni.ad)
        self._takimlar[yeni.ad] = yeni

    def mac_ekle(self, satir: str) -> None:
        ev_takim, ev_gol, dep_gol, dep_takim = mac_coz(satir)
        if ev_takim not in self._takimlar:
            raise KeyError(ev_takim)
        if dep_takim not in self._takimlar:
            raise KeyError(dep_takim)
        if (ev_takim, dep_takim) in self._oynanan_eslesmeler:
            raise ValueError("Bu eşleşme zaten girildi: " + ev_takim + " - " + dep_takim)
        self._takimlar[ev_takim].sonuc_isle(ev_gol, dep_gol)
        self._takimlar[dep_takim].sonuc_isle(dep_gol, ev_gol)
        self._oynanan_eslesmeler.add((ev_takim, dep_takim))

    def tablo(self) -> list[dict[str, Any]]:
        sirali: list[Takim] = sorted(
            self._takimlar.values(),
            key=lambda t: (-t.puan, -t.averaj, -t.atilan, t.ad),
        )
        sonuc: list[dict[str, Any]] = []
        for indeks, takim in enumerate(sirali, start=1):
            sonuc.append(
                {
                    "sira": indeks,
                    "takim": takim.ad,
                    "O": takim.oynanan,
                    "G": takim.galibiyet,
                    "B": takim.beraberlik,
                    "M": takim.maglubiyet,
                    "AG": takim.atilan,
                    "YG": takim.yenilen,
                    "AV": takim.averaj,
                    "P": takim.puan,
                }
            )
        return sonuc

    def lider(self) -> Optional[str]:
        satirlar: list[dict[str, Any]] = self.tablo()
        if not satirlar:
            return None
        return str(satirlar[0]["takim"])
