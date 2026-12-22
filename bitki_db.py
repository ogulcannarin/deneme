import datetime
import re
import sqlite3
from typing import Any, Callable, Optional, TypeVar

T = TypeVar('T')

ARALIK_MIN = 1
ARALIK_MAX = 365
_TARIH_DESEN = re.compile('([0-9]{4})-([0-9]{2})-([0-9]{2})')
_SEMA = [
    'CREATE TABLE IF NOT EXISTS bitkiler (id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT NOT NULL, ad_kucuk TEXT NOT NULL UNIQUE, aralik INTEGER NOT NULL CHECK (aralik BETWEEN 1 AND 365))',
    'CREATE TABLE IF NOT EXISTS sulamalar (id INTEGER PRIMARY KEY AUTOINCREMENT, bitki_id INTEGER NOT NULL REFERENCES bitkiler (id), tarih TEXT NOT NULL)',
]


def tarih_dogrula(tarih: Any) -> datetime.date:
    if not isinstance(tarih, str):
        raise ValueError('tarih YYYY-AA-GG biçiminde metin olmalı')
    eslesme = _TARIH_DESEN.fullmatch(tarih)
    if eslesme is None:
        raise ValueError('geçersiz tarih: {}'.format(tarih))
    try:
        return datetime.date(int(eslesme.group(1)), int(eslesme.group(2)), int(eslesme.group(3)))
    except ValueError:
        raise ValueError('geçersiz tarih: {}'.format(tarih)) from None


def _ara(conn: sqlite3.Connection, ad: Any) -> Optional[tuple[int, str, int]]:
    if not isinstance(ad, str):
        return None
    satir = conn.execute('SELECT id, ad, aralik FROM bitkiler WHERE ad_kucuk = ?', (ad.strip().lower(),)).fetchone()
    if satir is None:
        return None
    return (int(satir[0]), str(satir[1]), int(satir[2]))


def _bul_veya_hata(conn: sqlite3.Connection, ad: Any) -> tuple[int, str, int]:
    bitki = _ara(conn, ad)
    if bitki is None:
        raise KeyError(ad)
    return bitki


class BitkiDB:
    def __init__(self, yol: str) -> None:
        self.yol = yol
        self._calistir(self._sema_olustur)

    def _calistir(self, islem: Callable[[sqlite3.Connection], T]) -> T:
        conn = sqlite3.connect(self.yol)
        try:
            with conn:
                return islem(conn)
        finally:
            conn.close()

    @staticmethod
    def _sema_olustur(conn: sqlite3.Connection) -> None:
        for deyim in _SEMA:
            conn.execute(deyim)

    def ekle(self, ad: str, aralik: int, tarih: str) -> None:
        if not isinstance(ad, str) or not ad.strip():
            raise ValueError('bitki adı boş olamaz')
        if isinstance(aralik, bool) or not isinstance(aralik, int):
            raise ValueError('aralık tam sayı olmalı')
        if not ARALIK_MIN <= aralik <= ARALIK_MAX:
            raise ValueError('aralık 1 ile 365 arasında olmalı')
        tarih_dogrula(tarih)
        temiz_ad = ad.strip()
        self._calistir(lambda conn: self._ekle_islem(conn, temiz_ad, aralik, tarih))

    @staticmethod
    def _ekle_islem(conn: sqlite3.Connection, ad: str, aralik: int, tarih: str) -> None:
        if _ara(conn, ad) is not None:
            raise ValueError('bu bitki zaten kayıtlı: {}'.format(ad))
        imlec = conn.execute('INSERT INTO bitkiler (ad, ad_kucuk, aralik) VALUES (?, ?, ?)', (ad, ad.lower(), aralik))
        conn.execute('INSERT INTO sulamalar (bitki_id, tarih) VALUES (?, ?)', (imlec.lastrowid, tarih))

    def sula(self, ad: str, tarih: str) -> str:
        return self._calistir(lambda conn: self._sula_islem(conn, ad, tarih))

    @staticmethod
    def _sula_islem(conn: sqlite3.Connection, ad: str, tarih: str) -> str:
        bitki_id, _, aralik = _bul_veya_hata(conn, ad)
        yeni = tarih_dogrula(tarih)
        son_satir = conn.execute('SELECT MAX(tarih) FROM sulamalar WHERE bitki_id = ?', (bitki_id,)).fetchone()
        son = son_satir[0]
        if son is not None and tarih < son:
            raise ValueError('sulama tarihi son sulamadan ({}) önce olamaz'.format(son))
        conn.execute('INSERT INTO sulamalar (bitki_id, tarih) VALUES (?, ?)', (bitki_id, tarih))
        return (yeni + datetime.timedelta(days=aralik)).isoformat()

    def durum(self) -> list[tuple[str, str]]:
        return self._calistir(self._durum_islem)

    @staticmethod
    def _durum_islem(conn: sqlite3.Connection) -> list[tuple[str, str]]:
        satirlar = conn.execute(
            'SELECT b.ad, b.aralik, MAX(s.tarih) FROM bitkiler b JOIN sulamalar s ON s.bitki_id = b.id GROUP BY b.id'
        ).fetchall()
        sonuc: list[tuple[str, str]] = []
        for ad, aralik, son in satirlar:
            sonraki = (datetime.date.fromisoformat(son) + datetime.timedelta(days=int(aralik))).isoformat()
            sonuc.append((str(ad), sonraki))
        sonuc.sort(key=lambda kayit: (kayit[1], kayit[0].lower()))
        return sonuc

    def gecmis(self, ad: str) -> list[str]:
        return self._calistir(lambda conn: self._gecmis_islem(conn, ad))

    @staticmethod
    def _gecmis_islem(conn: sqlite3.Connection, ad: str) -> list[str]:
        bitki_id, _, _ = _bul_veya_hata(conn, ad)
        satirlar = conn.execute(
            'SELECT tarih FROM sulamalar WHERE bitki_id = ? ORDER BY tarih, id', (bitki_id,)
        ).fetchall()
        return [str(satir[0]) for satir in satirlar]

    def sil(self, ad: str) -> None:
        self._calistir(lambda conn: self._sil_islem(conn, ad))

    @staticmethod
    def _sil_islem(conn: sqlite3.Connection, ad: str) -> None:
        bitki_id, _, _ = _bul_veya_hata(conn, ad)
        conn.execute('DELETE FROM sulamalar WHERE bitki_id = ?', (bitki_id,))
        conn.execute('DELETE FROM bitkiler WHERE id = ?', (bitki_id,))
