import sqlite3
from typing import Any, Callable, Optional


class ButceYetersizError(ValueError):
    '''Fiyat, kişinin kalan bütçesini aşıyor.'''


def _metin_dogrula(deger: Any, alan: str) -> None:
    if not isinstance(deger, str) or deger == '':
        raise ValueError(f'{alan} boş olamaz')


def _tam_pozitif_dogrula(deger: Any, alan: str) -> None:
    if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
        raise ValueError(f'{alan} pozitif tam sayı olmalı')


def _kisi_butcesi(conn: sqlite3.Connection, ad: str) -> Optional[int]:
    satir = conn.execute('SELECT butce FROM kisi WHERE ad = ?', (ad,)).fetchone()
    if satir is None:
        return None
    return int(satir[0])


def _alinan_toplam(conn: sqlite3.Connection, ad: str) -> int:
    satir = conn.execute(
        'SELECT COALESCE(SUM(fiyat), 0) FROM fikir WHERE ad = ? AND alindi = 1',
        (ad,),
    ).fetchone()
    return int(satir[0])


class HediyeDB:
    '''Kişi, bütçe ve hediye fikirlerini bir SQLite dosyasında tutar.'''

    def __init__(self, yol: str) -> None:
        self.yol = yol
        conn = sqlite3.connect(yol, isolation_level=None)
        try:
            conn.execute(
                'CREATE TABLE IF NOT EXISTS kisi ('
                'ad TEXT PRIMARY KEY, butce INTEGER NOT NULL)'
            )
            conn.execute(
                'CREATE TABLE IF NOT EXISTS fikir ('
                'numara INTEGER PRIMARY KEY AUTOINCREMENT, '
                'ad TEXT NOT NULL, hediye TEXT NOT NULL, '
                'fiyat INTEGER NOT NULL, alindi INTEGER NOT NULL DEFAULT 0)'
            )
        finally:
            conn.close()

    def _oku(self, islem: Callable[[sqlite3.Connection], Any]) -> Any:
        conn = sqlite3.connect(self.yol, isolation_level=None)
        try:
            return islem(conn)
        finally:
            conn.close()

    def _yaz(self, islem: Callable[[sqlite3.Connection], Any]) -> Any:
        conn = sqlite3.connect(self.yol, isolation_level=None)
        try:
            conn.execute('BEGIN IMMEDIATE')
            try:
                sonuc = islem(conn)
            except Exception:
                conn.execute('ROLLBACK')
                raise
            conn.execute('COMMIT')
            return sonuc
        finally:
            conn.close()

    def kisi_ekle(self, ad: str, butce: int) -> None:
        _metin_dogrula(ad, 'kişi adı')
        _tam_pozitif_dogrula(butce, 'bütçe')

        def islem(conn: sqlite3.Connection) -> None:
            if _kisi_butcesi(conn, ad) is not None:
                raise ValueError('kişi zaten var')
            conn.execute('INSERT INTO kisi (ad, butce) VALUES (?, ?)', (ad, butce))

        self._yaz(islem)

    def fikir_ekle(self, ad: str, hediye: str, fiyat: int) -> int:
        _metin_dogrula(hediye, 'hediye')
        _tam_pozitif_dogrula(fiyat, 'fiyat')

        def islem(conn: sqlite3.Connection) -> int:
            if _kisi_butcesi(conn, ad) is None:
                raise KeyError(ad)
            imlec = conn.execute(
                'INSERT INTO fikir (ad, hediye, fiyat, alindi) VALUES (?, ?, ?, 0)',
                (ad, hediye, fiyat),
            )
            return int(imlec.lastrowid or 0)

        return int(self._yaz(islem))

    def al(self, numara: int) -> int:
        def islem(conn: sqlite3.Connection) -> int:
            satir = conn.execute(
                'SELECT ad, fiyat, alindi FROM fikir WHERE numara = ?', (numara,)
            ).fetchone()
            if satir is None:
                raise KeyError(numara)
            ad = str(satir[0])
            fiyat = int(satir[1])
            if satir[2]:
                raise ValueError('fikir zaten alınmış')
            butce = _kisi_butcesi(conn, ad)
            if butce is None:
                raise KeyError(ad)
            kalan = butce - _alinan_toplam(conn, ad)
            if fiyat > kalan:
                raise ButceYetersizError('bütçe yetersiz')
            conn.execute('UPDATE fikir SET alindi = 1 WHERE numara = ?', (numara,))
            return kalan - fiyat

        return int(self._yaz(islem))

    def sil(self, numara: int) -> None:
        def islem(conn: sqlite3.Connection) -> None:
            satir = conn.execute(
                'SELECT alindi FROM fikir WHERE numara = ?', (numara,)
            ).fetchone()
            if satir is None:
                raise KeyError(numara)
            if satir[0]:
                raise ValueError('alınmış fikir silinemez')
            conn.execute('DELETE FROM fikir WHERE numara = ?', (numara,))

        self._yaz(islem)

    def kalan(self, ad: str) -> int:
        def islem(conn: sqlite3.Connection) -> int:
            butce = _kisi_butcesi(conn, ad)
            if butce is None:
                raise KeyError(ad)
            return butce - _alinan_toplam(conn, ad)

        return int(self._oku(islem))

    def liste(self, ad: str) -> list[tuple[int, str, int, bool]]:
        def islem(conn: sqlite3.Connection) -> list[tuple[int, str, int, bool]]:
            if _kisi_butcesi(conn, ad) is None:
                raise KeyError(ad)
            satirlar = conn.execute(
                'SELECT numara, hediye, fiyat, alindi FROM fikir '
                'WHERE ad = ? ORDER BY numara',
                (ad,),
            ).fetchall()
            return [
                (int(n), str(h), int(f), bool(a)) for n, h, f, a in satirlar
            ]

        return list(self._oku(islem))
