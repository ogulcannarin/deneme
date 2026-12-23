import json
import re
from pathlib import Path
from typing import Union

_AY_DESENI = re.compile(r'([0-9]{4})-(0[1-9]|1[0-2])')


class DaireBulunamadi(KeyError):
    '''Daire kayitli degilse firlatilir.'''


class AidatBelirlenmemis(KeyError):
    '''Ayin aidati belirlenmemisse firlatilir.'''


def ay_gecerli(ay: object) -> bool:
    return isinstance(ay, str) and _AY_DESENI.fullmatch(ay) is not None


def tutar_gecerli(tutar: object) -> bool:
    return isinstance(tutar, int) and not isinstance(tutar, bool) and tutar > 0


def daire_no_gecerli(no: object) -> bool:
    return isinstance(no, int) and not isinstance(no, bool) and no > 0


class Kayit:
    def __init__(self, yol: Union[str, Path]) -> None:
        self._yol = Path(yol)
        self._aidatlar: dict[str, int] = {}
        self._daireler: dict[int, dict[str, int]] = {}
        if self._yol.exists():
            self._yukle()

    def _yukle(self) -> None:
        veri = json.loads(self._yol.read_text(encoding='utf-8'))
        aidatlar = veri.get('aidatlar', {})
        daireler = veri.get('daireler', {})
        self._aidatlar = {str(ay): int(tutar) for ay, tutar in aidatlar.items()}
        self._daireler = {
            int(no): {str(ay): int(odenen) for ay, odenen in odemeler.items()}
            for no, odemeler in daireler.items()
        }

    def _kopya(self) -> tuple[dict[str, int], dict[int, dict[str, int]]]:
        aidatlar = dict(self._aidatlar)
        daireler = {no: dict(odemeler) for no, odemeler in self._daireler.items()}
        return aidatlar, daireler

    def _kaydet(self, aidatlar: dict[str, int], daireler: dict[int, dict[str, int]]) -> None:
        veri = {
            'aidatlar': aidatlar,
            'daireler': {str(no): odemeler for no, odemeler in daireler.items()},
        }
        metin = json.dumps(veri, ensure_ascii=False, indent=2, sort_keys=True)
        gecici = self._yol.with_name(self._yol.name + '.tmp')
        gecici.write_text(metin, encoding='utf-8')
        gecici.replace(self._yol)
        self._aidatlar = aidatlar
        self._daireler = daireler

    def daire_ekle(self, no: int) -> None:
        if not daire_no_gecerli(no):
            raise ValueError('daire numarasi pozitif tam sayi olmali')
        if no in self._daireler:
            raise ValueError('daire zaten kayitli')
        aidatlar, daireler = self._kopya()
        daireler[no] = {}
        self._kaydet(aidatlar, daireler)

    def aidat_belirle(self, ay: str, tutar: int) -> None:
        if not ay_gecerli(ay):
            raise ValueError('ay YYYY-AA biciminde olmali')
        if not tutar_gecerli(tutar):
            raise ValueError('tutar pozitif tam sayi olmali')
        if ay in self._aidatlar:
            raise ValueError('bu ay icin aidat zaten belirlenmis')
        aidatlar, daireler = self._kopya()
        aidatlar[ay] = tutar
        self._kaydet(aidatlar, daireler)

    def ode(self, no: int, ay: str, tutar: int) -> int:
        if not daire_no_gecerli(no) or no not in self._daireler:
            raise DaireBulunamadi('daire bulunamadi')
        if ay not in self._aidatlar:
            raise AidatBelirlenmemis('aidat belirlenmemis')
        aidat = self._aidatlar[ay]
        odenen = self._daireler[no].get(ay, 0)
        kalan = aidat - odenen
        if not tutar_gecerli(tutar):
            raise ValueError('tutar pozitif tam sayi olmali')
        if tutar > kalan:
            raise ValueError('odeme kalan borctan fazla olamaz')
        aidatlar, daireler = self._kopya()
        daireler[no][ay] = odenen + tutar
        self._kaydet(aidatlar, daireler)
        return kalan - tutar

    def borc(self, no: int) -> list[tuple[str, int]]:
        if not daire_no_gecerli(no) or no not in self._daireler:
            raise DaireBulunamadi('daire bulunamadi')
        odemeler = self._daireler[no]
        sonuc: list[tuple[str, int]] = []
        for ay in sorted(self._aidatlar):
            kalan = self._aidatlar[ay] - odemeler.get(ay, 0)
            if kalan > 0:
                sonuc.append((ay, kalan))
        return sonuc

    def ozet(self, ay: str) -> tuple[int, int]:
        if ay not in self._aidatlar:
            raise AidatBelirlenmemis('aidat belirlenmemis')
        aidat = self._aidatlar[ay]
        toplanan = sum(odemeler.get(ay, 0) for odemeler in self._daireler.values())
        kalan = aidat * len(self._daireler) - toplanan
        return toplanan, kalan
