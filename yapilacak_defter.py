from typing import Iterable, Optional


class Defter:
    def __init__(
        self,
        isler: Optional[Iterable[tuple[int, str, bool]]] = None,
        sonraki_no: int = 1,
    ) -> None:
        self._isler: dict[int, tuple[str, bool]] = {}
        for no, metin, bitti in isler or []:
            self._isler[int(no)] = (str(metin), bool(bitti))
        en_buyuk = max(self._isler.keys(), default=0)
        self._sonraki_no: int = max(int(sonraki_no), en_buyuk + 1)
        self._gecmis: list[tuple] = []

    @property
    def sonraki_no(self) -> int:
        return self._sonraki_no

    def ekle(self, metin: str) -> int:
        if not isinstance(metin, str):
            raise TypeError('metin metin (str) olmalı')
        temiz = metin.strip()
        if not temiz:
            raise ValueError('metin boş olamaz')
        no = self._sonraki_no
        self._sonraki_no += 1
        self._isler[no] = (temiz, False)
        self._gecmis.append(('ekle', no))
        return no

    def bitir(self, no: int) -> None:
        if no not in self._isler:
            raise KeyError(no)
        metin, bitti = self._isler[no]
        if bitti:
            raise ValueError('iş zaten bitmiş')
        self._isler[no] = (metin, True)
        self._gecmis.append(('bitir', no))

    def sil(self, no: int) -> None:
        if no not in self._isler:
            raise KeyError(no)
        metin, bitti = self._isler.pop(no)
        self._gecmis.append(('sil', no, metin, bitti))

    def geri(self) -> None:
        if not self._gecmis:
            raise ValueError('geri alınacak işlem yok')
        kayit = self._gecmis.pop()
        islem = kayit[0]
        if islem == 'ekle':
            self._isler.pop(kayit[1], None)
        elif islem == 'bitir':
            no = kayit[1]
            metin, _ = self._isler[no]
            self._isler[no] = (metin, False)
        else:
            _, no, metin, bitti = kayit
            self._isler[no] = (metin, bitti)

    def isler(self) -> list[tuple[int, str, bool]]:
        return [
            (no, self._isler[no][0], self._isler[no][1])
            for no in sorted(self._isler)
        ]
