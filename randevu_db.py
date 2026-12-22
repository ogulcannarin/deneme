import re
import sqlite3
from datetime import datetime
from typing import Any

SURE_MIN = 5
SURE_MAX = 480
GUN_SONU = 1440
MESAI_BAS = '09:00'
MESAI_BIT = '18:00'
_SUTUNLAR = 'id, tarih, baslangic, bitis, sure, baslik'
_TARIH_DESENI = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_SAAT_DESENI = re.compile(r'([01][0-9]|2[0-3]):([0-5][0-9])')


class CakismaHatasi(ValueError):
    '''Yeni veya ertelenen randevunun mevcut bir randevuyla çakışması.'''

    def __init__(self, randevu: dict[str, Any]) -> None:
        super().__init__('çakışma')
        self.randevu = randevu


def _tarih_dogrula(tarih: object) -> str:
    if not isinstance(tarih, str) or _TARIH_DESENI.fullmatch(tarih) is None:
        raise ValueError('geçersiz tarih')
    try:
        datetime.strptime(tarih, '%Y-%m-%d')
    except ValueError:
        raise ValueError('geçersiz tarih') from None
    return tarih


def _saat_dakika(saat: object) -> int:
    if not isinstance(saat, str):
        raise ValueError('geçersiz saat')
    eslesme = _SAAT_DESENI.fullmatch(saat)
    if eslesme is None:
        raise ValueError('geçersiz saat')
    return int(eslesme.group(1)) * 60 + int(eslesme.group(2))


def _sure_dogrula(sure: object) -> int:
    if isinstance(sure, bool) or not isinstance(sure, int):
        raise ValueError('geçersiz süre')
    if not SURE_MIN <= sure <= SURE_MAX:
        raise ValueError('geçersiz süre')
    return sure


def _baslik_dogrula(baslik: object) -> str:
    if not isinstance(baslik, str) or not baslik.strip():
        raise ValueError('geçersiz başlık')
    return baslik.strip()


def _bitis_hesapla(baslangic: int, sure: int) -> int:
    bitis = baslangic + sure
    if bitis > GUN_SONU:
        raise ValueError('geçersiz süre')
    return bitis


def _dakika_metni(dakika: int) -> str:
    return f'{dakika // 60:02d}:{dakika % 60:02d}'


def _sozluk(satir: tuple[Any, ...]) -> dict[str, Any]:
    no, tarih, baslangic, bitis, sure, baslik = satir
    return {
        'id': no,
        'tarih': tarih,
        'saat': _dakika_metni(baslangic),
        'bitis': _dakika_metni(bitis),
        'sure': sure,
        'baslik': baslik,
    }


class Takvim:
    '''SQLite tabanlı randevu takvimi.'''

    def __init__(self, yol: str) -> None:
        baglanti = sqlite3.connect(yol)
        self._baglanti: sqlite3.Connection | None = baglanti
        with baglanti:
            baglanti.execute(
                'CREATE TABLE IF NOT EXISTS randevu ('
                'id INTEGER PRIMARY KEY AUTOINCREMENT, '
                'tarih TEXT NOT NULL, '
                'baslangic INTEGER NOT NULL, '
                'bitis INTEGER NOT NULL, '
                'sure INTEGER NOT NULL, '
                'baslik TEXT NOT NULL)'
            )

    def _bag(self) -> sqlite3.Connection:
        if self._baglanti is None:
            raise sqlite3.ProgrammingError('Takvim kapatıldı')
        return self._baglanti

    def _satir_al(self, no: object) -> tuple[Any, ...]:
        if not isinstance(no, int) or isinstance(no, bool):
            raise KeyError(no)
        satir = self._bag().execute(
            'SELECT ' + _SUTUNLAR + ' FROM randevu WHERE id = ?', (no,)
        ).fetchone()
        if satir is None:
            raise KeyError(no)
        return tuple(satir)

    def _cakisma_denetle(
        self, tarih: str, baslangic: int, bitis: int, haric_no: int | None
    ) -> None:
        sorgu = (
            'SELECT ' + _SUTUNLAR
            + ' FROM randevu WHERE tarih = ? AND baslangic < ? AND bitis > ?'
        )
        parametreler: list[Any] = [tarih, bitis, baslangic]
        if haric_no is not None:
            sorgu += ' AND id <> ?'
            parametreler.append(haric_no)
        sorgu += ' ORDER BY baslangic, id LIMIT 1'
        satir = self._bag().execute(sorgu, parametreler).fetchone()
        if satir is not None:
            raise CakismaHatasi(_sozluk(tuple(satir)))

    def ekle(self, tarih: str, saat: str, sure: int, baslik: str) -> int:
        gecerli_tarih = _tarih_dogrula(tarih)
        baslangic = _saat_dakika(saat)
        gecerli_sure = _sure_dogrula(sure)
        gecerli_baslik = _baslik_dogrula(baslik)
        bitis = _bitis_hesapla(baslangic, gecerli_sure)
        baglanti = self._bag()
        with baglanti:
            self._cakisma_denetle(gecerli_tarih, baslangic, bitis, None)
            imlec = baglanti.execute(
                'INSERT INTO randevu (tarih, baslangic, bitis, sure, baslik) '
                'VALUES (?, ?, ?, ?, ?)',
                (gecerli_tarih, baslangic, bitis, gecerli_sure, gecerli_baslik),
            )
            return int(imlec.lastrowid or 0)

    def bul(self, no: int) -> dict[str, Any]:
        return _sozluk(self._satir_al(no))

    def gun(self, tarih: str) -> list[dict[str, Any]]:
        gecerli_tarih = _tarih_dogrula(tarih)
        satirlar = self._bag().execute(
            'SELECT ' + _SUTUNLAR
            + ' FROM randevu WHERE tarih = ? ORDER BY baslangic, id',
            (gecerli_tarih,),
        ).fetchall()
        return [_sozluk(tuple(satir)) for satir in satirlar]

    def ertele(self, no: int, tarih: str, saat: str) -> None:
        mevcut = self._satir_al(no)
        numara = int(mevcut[0])
        gecerli_tarih = _tarih_dogrula(tarih)
        baslangic = _saat_dakika(saat)
        bitis = _bitis_hesapla(baslangic, int(mevcut[4]))
        baglanti = self._bag()
        with baglanti:
            self._cakisma_denetle(gecerli_tarih, baslangic, bitis, numara)
            baglanti.execute(
                'UPDATE randevu SET tarih = ?, baslangic = ?, bitis = ? WHERE id = ?',
                (gecerli_tarih, baslangic, bitis, numara),
            )

    def sil(self, no: int) -> None:
        self._satir_al(no)
        baglanti = self._bag()
        with baglanti:
            baglanti.execute('DELETE FROM randevu WHERE id = ?', (no,))

    def bos_araliklar(
        self, tarih: str, bas: str = MESAI_BAS, bit: str = MESAI_BIT
    ) -> list[tuple[str, str]]:
        gecerli_tarih = _tarih_dogrula(tarih)
        pencere_bas = _saat_dakika(bas)
        pencere_bit = _saat_dakika(bit)
        if pencere_bas >= pencere_bit:
            return []
        satirlar = self._bag().execute(
            'SELECT baslangic, bitis FROM randevu WHERE tarih = ? '
            'ORDER BY baslangic, id',
            (gecerli_tarih,),
        ).fetchall()
        bosluklar: list[tuple[int, int]] = []
        imlec_dakika = pencere_bas
        for kayit_bas, kayit_bit in satirlar:
            kirpilmis_bas = max(int(kayit_bas), pencere_bas)
            kirpilmis_bit = min(int(kayit_bit), pencere_bit)
            if kirpilmis_bit <= kirpilmis_bas:
                continue
            if kirpilmis_bas > imlec_dakika:
                bosluklar.append((imlec_dakika, kirpilmis_bas))
            imlec_dakika = max(imlec_dakika, kirpilmis_bit)
        if imlec_dakika < pencere_bit:
            bosluklar.append((imlec_dakika, pencere_bit))
        return [(_dakika_metni(a), _dakika_metni(b)) for a, b in bosluklar]

    def kapat(self) -> None:
        if self._baglanti is not None:
            self._baglanti.close()
            self._baglanti = None
